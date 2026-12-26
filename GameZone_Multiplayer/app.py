import os, random, string, time
from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

GAMES = [
    ("tic-tac-toe", "Tic Tac Toe", "Strategy", "Take turns placing X and O."),
    ("rps", "Rock Paper Scissors", "Battle", "Choose rock, paper or scissors."),
    ("connect-four", "Connect Four", "Strategy", "Race to connect four."),
    ("number-guess", "Number Guess", "Puzzle", "Guess the secret number."),
    ("quiz", "Quiz Battle", "Brain", "Answer quick general knowledge questions."),
    ("math", "Math Battle", "Brain", "Solve a maths challenge."),
    ("scramble", "Word Scramble", "Word", "Unscramble the mixed-up word."),
    ("hangman", "Hangman", "Word", "Guess the hidden word one letter at a time."),
    ("memory", "Memory Match", "Puzzle", "Remember and repeat the sequence."),
    ("dice", "Dice Battle", "Battle", "Roll and beat your opponent."),
    ("snake", "Snake Challenge", "Arcade", "Complete a quick direction challenge."),
    ("pong", "Pong Duel", "Arcade", "Choose the correct paddle response."),
    ("reaction", "Reaction Test", "Arcade", "React as quickly as you can."),
    ("typing", "Typing Challenge", "Skill", "Type the target phrase correctly."),
    ("color", "Color Match", "Skill", "Identify the displayed color."),
    ("quick-tap", "Quick Tap", "Arcade", "Complete the tap challenge."),
    ("higher-lower", "Higher or Lower", "Puzzle", "Predict whether the next number is higher."),
    ("true-false", "True or False", "Brain", "Judge a fact correctly."),
    ("math-sprint", "Math Sprint", "Brain", "Solve a rapid calculation."),
    ("word-chain", "Word Chain", "Word", "Enter a word beginning with the required letter."),
    ("dots", "Dots and Boxes", "Strategy", "Choose a side to claim a point."),
    ("pattern", "Pattern Memory", "Puzzle", "Repeat the displayed pattern."),
    ("speed", "Speed Challenge", "Arcade", "Solve the challenge before time runs out."),
    ("treasure", "Treasure Hunt", "Puzzle", "Choose the hidden treasure chest."),
    ("color-code", "Color Code", "Puzzle", "Crack the simple color code.")
]
GAME_MAP = {g[0]: {"id":g[0], "name":g[1], "category":g[2], "description":g[3]} for g in GAMES}
rooms = {}

def new_code():
    while True:
        code = ''.join(random.choices(string.digits, k=6))
        if code not in rooms:
            return code

def public_room(code):
    r = rooms[code]
    return {
        "code": code, "players": list(r["players"].values()),
        "game": r.get("game"), "scores": r["scores"],
        "status": r["status"], "round": r["round"],
        "challenge": r.get("challenge"), "results": r.get("results", {})
    }

def make_challenge(game_id):
    a, b = random.randint(2, 15), random.randint(2, 12)
    if game_id in ("math", "math-sprint", "speed"):
        return {"type":"input", "question":f"What is {a} × {b}?", "answer":str(a*b), "hint":"Multiply the two numbers."}
    if game_id in ("number-guess", "treasure"):
        n = random.randint(1, 20)
        return {"type":"input", "question":"Guess the secret number (1–20).", "answer":str(n), "hint":"Try a number from 1 to 20."}
    if game_id in ("scramble", "word-chain", "hangman"):
        words = ["PLANET", "PYTHON", "GARDEN", "PUZZLE", "ROCKET", "SCHOOL", "ORANGE"]
        word = random.choice(words)
        mixed = ''.join(random.sample(word, len(word)))
        return {"type":"input", "question":f"Unscramble this word: {mixed}", "answer":word.lower(), "hint":"Enter the word in lowercase or uppercase."}
    if game_id in ("quiz", "true-false"):
        q = random.choice([
            ("Which planet is known as the Red Planet?", "mars"),
            ("How many sides does a hexagon have?", "6"),
            ("Is the Sun a star? (true/false)", "true"),
            ("Which is the largest ocean?", "pacific"),
            ("How many days are in a leap year?", "366")
        ])
        return {"type":"input", "question":q[0], "answer":q[1], "hint":"Think carefully."}
    if game_id == "higher-lower":
        n = random.randint(1, 9)
        return {"type":"choice", "question":f"The first number is {n}. Is the next number ({random.randint(10,20)}) higher or lower?", "answer":"higher", "options":["higher","lower"], "hint":"Compare the two numbers."}
    if game_id == "rps":
        return {"type":"choice", "question":"Choose your move.", "answer":"", "options":["rock","paper","scissors"], "hint":"Rock beats scissors; paper beats rock; scissors beats paper."}
    if game_id == "dice":
        return {"type":"choice", "question":"Pick a number. The server rolls a die; exact match wins a bonus.", "answer":str(random.randint(1,6)), "options":["1","2","3","4","5","6"], "hint":"Pick from 1 to 6."}
    if game_id in ("color", "color-code"):
        c = random.choice(["red","blue","green","yellow","purple"])
        return {"type":"choice", "question":f"Select the color: {c.upper()}", "answer":c, "options":["red","blue","green","yellow","purple"], "hint":"Match the color name."}
    if game_id in ("memory", "pattern"):
        seq = ''.join(random.choices("1234", k=4))
        return {"type":"input", "question":f"Remember this pattern and enter it: {seq}", "answer":seq, "hint":"Repeat the four digits in order."}
    if game_id in ("reaction", "quick-tap", "snake", "pong", "connect-four", "tic-tac-toe", "dots"):
        return {"type":"choice", "question":"Quick challenge: choose the correct answer to score this round.", "answer":"ready", "options":["ready","go","play"], "hint":"Choose READY."}
    if game_id == "typing":
        phrase = random.choice(["game zone", "play together", "level up", "great player"])
        return {"type":"input", "question":f"Type exactly: {phrase}", "answer":phrase, "hint":"Spaces matter."}
    return {"type":"choice", "question":"Choose the correct answer.", "answer":"yes", "options":["yes","no"], "hint":"Choose yes."}

@app.route("/")
def home():
    return render_template("index.html", games=[{"id":g[0],"name":g[1],"category":g[2],"description":g[3]} for g in GAMES])

@socketio.on("create_room")
def create_room(data):
    name = (data.get("name") or "Player 1")[:18]
    code = new_code()
    rooms[code] = {"players": {request.sid:name}, "scores": {request.sid:0},
                   "status":"waiting", "game":None, "round":0, "results":{}}
    join_room(code)
    emit("room_update", public_room(code), room=code)

@socketio.on("join_room")
def join_existing(data):
    code = str(data.get("code","")).strip()
    name = (data.get("name") or "Player 2")[:18]
    if code not in rooms:
        emit("error_message", {"message":"Room code not found. Check the 6 digits."})
        return
    r = rooms[code]
    if len(r["players"]) >= 2 and request.sid not in r["players"]:
        emit("error_message", {"message":"This room already has two players."})
        return
    r["players"][request.sid] = name
    r["scores"].setdefault(request.sid, 0)
    join_room(code)
    emit("room_update", public_room(code), room=code)

@socketio.on("start_game")
def start_game(data):
    code, game_id = data.get("code"), data.get("game")
    if code not in rooms or game_id not in GAME_MAP:
        return
    r = rooms[code]
    if request.sid not in r["players"]:
        return
    r["game"] = game_id
    r["status"] = "playing"
    r["round"] += 1
    r["results"] = {}
    r["challenge"] = make_challenge(game_id)
    emit("room_update", public_room(code), room=code)

@socketio.on("submit_answer")
def submit_answer(data):
    code = data.get("code")
    if code not in rooms or request.sid not in rooms[code]["players"]:
        return
    r = rooms[code]
    if r["status"] != "playing" or request.sid in r["results"]:
        return
    challenge = r["challenge"]
    answer = str(data.get("answer","")).strip().lower()
    expected = str(challenge.get("answer","")).strip().lower()
    game_id = r.get("game")
    if game_id == "rps":
        opponent = [sid for sid in r["players"] if sid != request.sid]
        r["results"][request.sid] = {"answer":answer, "score":0, "correct":True}
    else:
        correct = answer == expected
        points = 10 if correct else 0
        r["scores"][request.sid] = r["scores"].get(request.sid,0) + points
        r["results"][request.sid] = {"answer":answer, "score":points, "correct":correct}
    if len(r["results"]) == len(r["players"]):
        if game_id == "rps" and len(r["players"]) == 2:
            vals = list(r["results"].values())
            a, b = vals[0]["answer"], vals[1]["answer"]
            wins = {"rock":"scissors","paper":"rock","scissors":"paper"}
            if a == b:
                pass
            elif wins.get(a) == b:
                sids = list(r["results"].keys()); r["scores"][sids[0]] += 10
            elif wins.get(b) == a:
                sids = list(r["results"].keys()); r["scores"][sids[1]] += 10
        r["status"] = "round_done"
    emit("room_update", public_room(code), room=code)

@socketio.on("next_round")
def next_round(data):
    code = data.get("code")
    if code not in rooms or request.sid not in rooms[code]["players"]:
        return
    r = rooms[code]
    r["round"] += 1
    r["results"] = {}
    r["challenge"] = make_challenge(r["game"])
    r["status"] = "playing"
    emit("room_update", public_room(code), room=code)

@socketio.on("disconnect")
def disconnect():
    for code, r in list(rooms.items()):
        if request.sid in r["players"]:
            r["players"].pop(request.sid, None)
            r["scores"].pop(request.sid, None)
            r["results"].pop(request.sid, None)
            if not r["players"]:
                rooms.pop(code, None)
            else:
                emit("room_update", public_room(code), room=code)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
