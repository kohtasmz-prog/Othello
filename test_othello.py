# tests/test_othello_unit.py
import pytest
from othello import (
    new_board, BLACK, WHITE, EMPTY,
    legal_moves, apply_move, score, cpu_choose_move, check_gameover_and_skip
)

def test_initial_board_setup():
    b = new_board()
    # 中央の4石
    assert b[3][3] == WHITE
    assert b[3][4] == BLACK
    assert b[4][3] == BLACK
    assert b[4][4] == WHITE
    # それ以外は空
    zeros = sum(cell == EMPTY for row in b for cell in row)
    assert zeros == 60

def test_initial_legal_moves():
    b = new_board()
    assert set(legal_moves(b, BLACK)) == {(2,3),(3,2),(4,5),(5,4)}
    assert set(legal_moves(b, WHITE)) == {(2,4),(3,5),(4,2),(5,3)}

def test_apply_move_and_score():
    b = new_board()
    ok = apply_move(b, 2, 3, BLACK)
    assert ok
    # (3,3) が白→黒に反転しているはず
    assert b[3][3] == BLACK
    # スコアは黒が増える
    bb, ww = score(b)
    assert bb > ww

def test_cpu_choose_move_exists():
    b = new_board()
    # 黒が1手入れてからCPU（白）に選ばせる
    apply_move(b, 2, 3, BLACK)
    m = cpu_choose_move(b, WHITE)
    # 置ける局面なのでNoneではないはず
    assert m is not None

def test_pass_and_gameover_logic():
    b = new_board()
    # あえて超局所的な人工盤面にして「両者打てず→終局」を検査
    # 8x8 をすべて黒にして、1マスだけ白を置く（合法手なし想定）
    for r in range(8):
        for c in range(8):
            b[r][c] = BLACK
    b[0][0] = WHITE
    turn, over = check_gameover_and_skip(b, BLACK)
    assert over is True
