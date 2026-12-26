import os, random, string
from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, emit

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "replace-this-with-a-long-random-secret")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")
rooms = {}

GAMES = [
("tic-tac-toe","Tic Tac Toe","Strategy","Take turns placing X and O."),
("rps","Rock Paper Scissors","Battle","Choose rock, paper or scissors."),
("connect-four","Connect Four","Strategy","Drop discs and connect four."),
("number-guess","Number Guess","Puzzle","Find the hidden number."),
("quiz","Quiz Battle","Brain","Answer a multiple-choice question."),
("math","Math Battle","Brain","Solve the equation."),
("scramble","Word Scramble","Word","Unscramble the word."),
("hangman","Word Guess","Word","Guess the hidden word."),
("memory","Memory Match","Puzzle","Find matching pairs."),
("dice","Dice Duel","Battle","Roll higher than your opponent."),
("snake","Snake Snack","Arcade","Collect snacks and avoid walls."),
("pong","Pong Paddle","Arcade","Keep the ball in play."),
("reaction","Reaction Rush","Arcade","Tap when the signal turns green."),
("typing","Typing Dash","Skill","Type the phrase accurately."),
("color","Color Pop","Skill","Choose the named color."),
("quick-tap","Quick Tap","Arcade","Tap targets before time runs out."),
("higher-lower","Higher or Lower","Puzzle","Predict the next number."),
("true-false","True or False","Brain","Judge the statement."),
("math-sprint","Math Sprint","Brain","Solve quick sums."),
("word-chain","Word Chain","Word","Continue the word chain."),
("dots","Dots & Boxes","Strategy","Claim a box by drawing its fourth edge."),
("pattern","Pattern Memory","Puzzle","Repeat the light sequence."),
("speed","Speed Sort","Arcade","Sort items into the right group."),
("treasure","Treasure Hunt","Puzzle","Pick the hidden treasure chest."),
("color-code","Color Code","Puzzle","Crack the color sequence.")
]

def code6():
    while True:
        c = ''.join(random.choices(string.digits, k=6))
        if c not in rooms: return c

def room_view(c):
    r = rooms[c]
    return {"code":c, "players":list(r["players"].values()), "game":r.get("game"),
            "board":r.get("board"), "turn":r.get("turn"), "winner":r.get("winner"),
            "status":r["status"], "message":r.get("message","")}

@app.route("/")
def home():
    return render_template("index.html", games=GAMES)

@socketio.on("create_room")
def create_room(data):
    name = (data.get("name") or "Player 1")[:16]
    c = code6()
    rooms[c] = {"players":{request.sid:name}, "status":"waiting", "game":None,
                "board":[""]*9, "turn":None, "winner":None, "marks":{}}
    join_room(c)
    emit("room_update", room_view(c), room=c)

@socketio.on("join_room")
def join_existing(data):
    c = str(data.get("code","")).strip()
    name = (data.get("name") or "Player 2")[:16]
    if c not in rooms:
        emit("error_message", {"message":"Room code not found."}); return
    r = rooms[c]
    if len(r["players"]) >= 2 and request.sid not in r["players"]:
        emit("error_message", {"message":"Room is full (2 players maximum)."}); return
    r["players"][request.sid] = name
    join_room(c)
    emit("room_update", room_view(c), room=c)

@socketio.on("start_game")
def start_game(data):
    c, gid = data.get("code"), data.get("game")
    if c not in rooms or request.sid not in rooms[c]["players"]: return
    r = rooms[c]
    if len(r["players"]) < 2:
        emit("error_message", {"message":"Invite a second player first."}); return
    if gid not in ("tic-tac-toe", "rps"): 
        emit("error_message", {"message":"Room multiplayer is currently available for Tic Tac Toe and Rock Paper Scissors. Other arcade games can be played solo."}); return
    r.update(game=gid, status="playing", winner=None, message="")
    ids = list(r["players"])
    r["marks"] = {ids[0]:"X", ids[1]:"O"}
    r["turn"] = ids[0]
    r["board"] = [""]*9
    emit("room_update", room_view(c), room=c)

@socketio.on("ttt_move")
def ttt_move(data):
    c, i = data.get("code"), data.get("index")
    if c not in rooms: return
    r = rooms[c]
    if r.get("game") != "tic-tac-toe" or r["status"] != "playing": return
    if request.sid != r.get("turn") or not isinstance(i, int) or not 0 <= i < 9 or r["board"][i]: return
    r["board"][i] = r["marks"][request.sid]
    wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    line = next((x for x in wins if r["board"][x[0]] and r["board"][x[0]] == r["board"][x[1]] == r["board"][x[2]]), None)
    if line:
        r["status"]="round_done"; r["winner"]=r["players"][request.sid]; r["message"]=r["winner"]+" wins!"
    elif all(r["board"]):
        r["status"]="round_done"; r["message"]="It's a draw!"
    else:
        r["turn"] = next(s for s in r["players"] if s != request.sid)
    emit("room_update", room_view(c), room=c)

@socketio.on("rps_move")
def rps_move(data):
    c, move = data.get("code"), data.get("move")
    if c not in rooms or move not in ("rock","paper","scissors"): return
    r=rooms[c]
    if r.get("game")!="rps" or r["status"]!="playing" or request.sid not in r["players"]: return
    r.setdefault("moves",{})[request.sid]=move
    if len(r["moves"])==2:
        ids=list(r["players"]); a,b=r["moves"][ids[0]],r["moves"][ids[1]]
        win={"rock":"scissors","paper":"rock","scissors":"paper"}
        r["message"]="Draw!" if a==b else (r["players"][ids[0]]+" wins!" if win[a]==b else r["players"][ids[1]]+" wins!")
        r["status"]="round_done"
    emit("room_update",room_view(c),room=c)

@socketio.on("next_round")
def next_round(data):
    c=data.get("code")
    if c not in rooms or request.sid not in rooms[c]["players"]: return
    r=rooms[c]
    r.update(status="playing",winner=None,message="",board=[""]*9,turn=next(iter(r["players"])))
    r["moves"]={}
    emit("room_update",room_view(c),room=c)

@socketio.on("disconnect")
def disconnect():
    for c,r in list(rooms.items()):
        if request.sid in r["players"]:
            r["players"].pop(request.sid,None)
            if not r["players"]: rooms.pop(c,None)
            else:
                r["status"]="waiting"
                emit("room_update",room_view(c),room=c)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
