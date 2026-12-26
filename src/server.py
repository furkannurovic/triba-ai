"""Local web server for the Triba app. Start it with: python src/server.py"""

from flask import Flask, request

from api import answer_ai_move_request, answer_move_request, answer_state_request

HOST = "127.0.0.1"
PORT = 5001   # 5000 is taken by AirPlay on macOS

app = Flask(__name__)


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.post("/api/state")
def state():
    return answer_state_request(request.get_json(silent=True))


@app.post("/api/move")
def move():
    return answer_move_request(request.get_json(silent=True))


@app.post("/api/ai-move")
def ai_move():
    return answer_ai_move_request(request.get_json(silent=True))


def warm_up():
    # Numba compiles on first use; doing it now keeps the first click fast.
    game = {"width": 3, "height": 3, "removed": [], "moves": []}
    answer_state_request(game)
    answer_move_request({**game, "triangle": [[0, 0], [1, 0], [0, 1]]})
    answer_ai_move_request({"width": 5, "height": 5, "removed": [], "moves": [], "time_limit": 0.1})


if __name__ == "__main__":
    warm_up()
    print(f"Triba: http://{HOST}:{PORT}")
    app.run(host=HOST, port=PORT)
