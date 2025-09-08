# app.py
from flask import Flask, jsonify, request, session, render_template
from othello import (
    new_board, score, apply_move, legal_moves,
    BLACK, WHITE, cpu_choose_move, check_gameover_and_skip
)

app = Flask(__name__)
app.secret_key = "dev-secret-change-me"  # 学習用

def get_state():
    if "board" not in session:
        session["board"] = new_board()
        session["turn"] = BLACK
        session["gameover"] = False
    return session["board"], session["turn"], session["gameover"]

def set_state(board, turn, gameover=False):
    session["board"] = board
    session["turn"] = turn
    session["gameover"] = gameover

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/state")
def api_state():
    board, turn, gameover = get_state()
    b, w = score(board)
    return jsonify({
        "board": board, "turn": turn, "gameover": gameover,
        "score": {"black": b, "white": w},
        "human": BLACK, "cpu": WHITE
    })

@app.route("/api/reset", methods=["POST"])
def api_reset():
    set_state(new_board(), BLACK, False)
    return jsonify({"ok": True})

@app.route("/api/move", methods=["POST"])
def api_move():
    data = request.get_json(force=True)
    r = int(data["r"]); c = int(data["c"])

    board, turn, gameover = get_state()
    if gameover:
        return jsonify({"ok": False, "msg": "Game over"})
    if turn != BLACK:
        return jsonify({"ok": False, "msg": "Not your turn"})
    if (r, c) not in legal_moves(board, BLACK):
        return jsonify({"ok": False, "msg": "Illegal move"})

    # 1) 人間の手（BLACK）
    apply_move(board, r, c, BLACK)

    # 2) 次に WHITE の番だが、打てる？打てない？（パス／終局）
    next_turn, over = check_gameover_and_skip(board, WHITE)
    if over:
        set_state(board, next_turn, True)
        b, w = score(board)
        return jsonify({"ok": True, "board": board, "turn": next_turn, "gameover": True,
                        "score": {"black": b, "white": w}, "note": "終局"})

    if next_turn == BLACK:
        # CPU は打てずパス → 手番は人間へ
        set_state(board, BLACK, False)
        b, w = score(board)
        return jsonify({"ok": True, "board": board, "turn": BLACK, "gameover": False,
                        "score": {"black": b, "white": w}, "note": "CPUがパス"})

    # 3) CPU（WHITE）の手を指す
    cpu_move = cpu_choose_move(board, WHITE)
    if cpu_move is not None:
        apply_move(board, cpu_move[0], cpu_move[1], WHITE)

    # 4) 次に BLACK の番だが、ここでもパス／終局を判定
    next_turn, over = check_gameover_and_skip(board, BLACK)
    set_state(board, next_turn, over)
    b, w = score(board)
    note = f"CPU: {cpu_move}" if cpu_move is not None else "CPUが打てず？"
    return jsonify({"ok": True, "board": board, "turn": next_turn, "gameover": over,
                    "score": {"black": b, "white": w}, "note": note})

if __name__ == "__main__":
    app.run(debug=True)
