
import os
import random
import string
from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "gamezone-secret")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

rooms = {}

GAMES = [
    {"id": "tic-tac-toe", "name": "Tic Tac Toe", "icon": "⭕"},
    {"id": "rps", "name": "Rock Paper Scissors", "icon": "✊"},
    {"id": "scramble", "name": "Word Scramble", "icon": "🔤"},
    {"id": "word-guess", "name": "Word Guess", "icon": "🕵️"},
    {"id": "memory", "name": "Memory Match", "icon": "🃏"},
    {"id": "dice", "name": "Dice Duel", "icon": "🎲"}
]

WORDS = ["GARDEN", "PLANET", "PYTHON", "ROCKET", "SCHOOL", "ORANGE"]

def make_code():
    while True:
        code = ''.join(random.choices(string.digits, k=6))
        if code not in rooms:
            return code

def room_data(code):
    room = rooms[code]
    return {
        "code": code,
        "players": room["players"],
        "game": room.get("game"),
        "state": room.get("state"),
        "scores": room["scores"],
        "message": room.get("message", "")
    }

def broadcast(code):
    socketio.emit("room_update", room_data(code), to=code)

@app.route("/")
def index():
    return render_template("index.html", games=GAMES)

@socketio.on("create_room")
def create_room(data):
    name = str(data.get("name", "Player 1"))[:20]
    code = make_code()

    rooms[code] = {
        "players": [{"name": name, "sid": request.sid}],
        "game": None,
        "state": None,
        "scores": [0, 0],
        "message": "Waiting for Player 2"
    }

    join_room(code)
    emit("room_created", {"code": code})
    broadcast(code)

@socketio.on("join_room")
def join_game(data):
    code = str(data.get("code", "")).strip()
    name = str(data.get("name", "Player 2"))[:20]

    if code not in rooms:
        emit("error_message", "Room not found.")
        return

    room = rooms[code]

    if len(room["players"]) >= 2:
        emit("error_message", "Room is full.")
        return

    room["players"].append({"name": name, "sid": request.sid})
    join_room(code)
    room["message"] = "Both players connected!"
    emit("room_joined", {"code": code})
    broadcast(code)

@socketio.on("start_game")
def start_game(data):
    code = data.get("code")
    game = data.get("game")

    if code not in rooms or game not in [g["id"] for g in GAMES]:
        return

    room = rooms[code]

    if len(room["players"]) != 2:
        emit("error_message", "Wait for both players.")
        return

    room["game"] = game
    room["scores"] = [0, 0]
    room["message"] = "Game started!"

    if game == "tic-tac-toe":
        room["state"] = {
            "board": [""] * 9,
            "turn": 0,
            "over": False
        }

    elif game == "rps":
        room["state"] = {"choices": [None, None], "round": 1}

    elif game == "scramble":
        word = random.choice(WORDS)
        mixed = list(word)
        random.shuffle(mixed)
        room["state"] = {
            "word": word,
            "question": "".join(mixed),
            "answers": [None, None]
        }

    elif game == "word-guess":
        word = random.choice(WORDS)
        room["state"] = {
            "word": word,
            "attempts": [0, 0],
            "answers": [None, None]
        }

    elif game == "memory":
        cards = ["🍎", "🍌", "🍇", "🍒", "🍋", "🍉"]
        deck = cards * 2
        random.shuffle(deck)
        room["state"] = {
            "deck": deck,
            "matched": [],
            "turn": 0,
            "selected": []
        }

    elif game == "dice":
        room["state"] = {
            "rolls": [None, None],
            "round": 1
        }

    broadcast(code)

def player_index(room):
    for i, player in enumerate(room["players"]):
        if player["sid"] == request.sid:
            return i
    return -1

@socketio.on("game_action")
def game_action(data):
    code = data.get("code")

    if code not in rooms:
        return

    room = rooms[code]
    index = player_index(room)

    if index == -1 or len(room["players"]) != 2:
        return

    state = room["state"]
    game = room["game"]
    action = data.get("action")

    if not state:
        return

    if game == "tic-tac-toe":
        if state["over"] or state["turn"] != index:
            return

        pos = data.get("position")

        if not isinstance(pos, int) or not 0 <= pos < 9:
            return

        if state["board"][pos]:
            return

        state["board"][pos] = "X" if index == 0 else "O"

        wins = [
            [0,1,2], [3,4,5], [6,7,8],
            [0,3,6], [1,4,7], [2,5,8],
            [0,4,8], [2,4,6]
        ]

        winner = next(
            (state["board"][line[0]] for line in wins
             if state["board"][line[0]] and
             state["board"][line[0]] == state["board"][line[1]] == state["board"][line[2]]),
            None
        )

        if winner:
            state["over"] = True
            room["scores"][index] += 1
            room["message"] = room["players"][index]["name"] + " wins!"
        elif all(state["board"]):
            state["over"] = True
            room["message"] = "Draw!"
        else:
            state["turn"] = 1 - index

    elif game == "rps":
        choice = str(action).lower()
        if choice not in ["rock", "paper", "scissors"]:
            return

        if state["choices"][index] is not None:
            return

        state["choices"][index] = choice

        if all(state["choices"]):
            a, b = state["choices"]

            if a == b:
                room["message"] = "Round Draw!"
            elif (a, b) in [
                ("rock", "scissors"),
                ("paper", "rock"),
                ("scissors", "paper")
            ]:
                room["scores"][0] += 1
                room["message"] = "Player 1 wins the round!"
            else:
                room["scores"][1] += 1
                room["message"] = "Player 2 wins the round!"

            state["choices"] = [None, None]
            state["round"] += 1

    elif game == "scramble":
        if state["answers"][index] is not None:
            return

        answer = str(action).strip().upper()

        if answer != state["word"]:
            emit("error_message", "Not correct. Try again!")
            return

        state["answers"][index] = True
        room["scores"][index] += 1
        room["message"] = room["players"][index]["name"] + " solved the word!"

        if all(state["answers"]):
            state["word"] = random.choice(WORDS)
            mixed = list(state["word"])
            random.shuffle(mixed)
            state["question"] = "".join(mixed)
            state["answers"] = [None, None]

    elif game == "word-guess":
        answer = str(action).strip().upper()

        if state["answers"][index] is not None:
            return

        if answer == state["word"]:
            state["answers"][index] = True
            room["scores"][index] += 1
            room["message"] = room["players"][index]["name"] + " guessed correctly!"

            if all(state["answers"]):
                state["word"] = random.choice(WORDS)
                state["answers"] = [None, None]
                state["attempts"] = [0, 0]
        else:
            state["attempts"][index] += 1
            emit("error_message", "Wrong guess. Try again!")

    elif game == "memory":
        pos = action

        if not isinstance(pos, int) or not 0 <= pos < len(state["deck"]):
            return

        if pos in state["matched"] or pos in state["selected"]:
            return

        state["selected"].append(pos)

        if len(state["selected"]) == 2:
            a, b = state["selected"]

            if state["deck"][a] == state["deck"][b]:
                state["matched"].extend([a, b])
                room["scores"][index] += 1
                room["message"] = "Pair matched!"
            else:
                room["message"] = "No match. Next player's turn."
                state["turn"] = 1 - index

            state["selected"] = []

    elif game == "dice":
        if state["rolls"][index] is not None:
            return

        state["rolls"][index] = random.randint(1, 6)

        if all(x is not None for x in state["rolls"]):
            a, b = state["rolls"]

            if a > b:
                room["scores"][0] += 1
                room["message"] = "Player 1 wins this round!"
            elif b > a:
                room["scores"][1] += 1
                room["message"] = "Player 2 wins this round!"
            else:
                room["message"] = "Dice Draw!"

            state["rolls"] = [None, None]
            state["round"] += 1

    broadcast(code)

@socketio.on("disconnect")
def disconnect():
    for code, room in list(rooms.items()):
        for player in room["players"]:
            if player["sid"] == request.sid:
                room["message"] = player["name"] + " disconnected."
                broadcast(code)
                return

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
