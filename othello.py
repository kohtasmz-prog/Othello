from typing import List, Tuple, Optional
import copy
 
EMPTY, BLACK, WHITE = 0, 1, -1

DIRECTIONS = [(-1,-1),(-1,0),(-1,1),
              (0,-1),         (0,1),
              (1,-1),(1,0),  (1,1)]

def in_bounds(r:int, c:int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8 

def new_board():
    b = [[EMPTY]*8 for _ in range(8)]   #8x8の盤面を０で埋める
    b[3][3] = WHITE
    b[3][4] = BLACK
    b[4][3] = BLACK
    b[4][4] = WHITE
    return b

def flips_if_place(board: list, r:int, c:int, color:int)-> List[Tuple[int,int]]:  #boardは盤面のリスト　rcは置きたい場所
    if board[r][c] != EMPTY:                                                      #ひっくり返せる座標を返す
        return[]   #指定した場所が空白でなければ空を返す
    
    flips = []
    for dr, dc in DIRECTIONS:
        path = []
        rr, cc = r + dr, c + dc
         
        while in_bounds(rr, cc) and board[rr][cc] == -color:
            path.append((rr,cc))
            rr += dr
            cc += dc

        if path and in_bounds(rr, cc) and board[rr][cc] == color:
                flips.extend(path)

    return flips
    

def legal_moves(board: list, color:int):
    ms = []
    for r in range(8):
        for c in range(8):
            if flips_if_place(board, r, c, color):
                ms.append((r,c))
    
    return ms

def apply_move(board:list, r:int, c:int, color:int) -> bool: # boolは論理型　->は返す値を示す飾り
    flips = flips_if_place(board, r, c, color)
    if not flips:
        return False
    board[r][c] = color
    for rr, cc in flips:
        board[rr][cc] = color
        return True

def score(board) ->tuple[int, int]:
    """(black_count, white_count)を返す"""
    b = sum(cell == BLACK for row in board for cell in row)
    w = sum(cell == WHITE for row in board for cell in row)
    return b, w

def has_legal_moves(board, color:int) -> bool:
    return any(flips_if_place(board, r, c, color)
               for r in range(8) for c in range(8))

def check_gameover_and_skip(board, turn:int) -> tuple[int, bool]:

    """
    現在 turn の手番について：
      - その色が打てれば turn 維持, 終局False
      - 打てなければ相手に手番を渡す（パス）
      - 両者とも打てなければ終局True
    戻り値: (次の手番, 終局フラグ)
    """
    if has_legal_moves(board, turn):
        return turn, False
    
    other = -turn
    if has_legal_moves(board, turn):
        return other, False
    
    return turn, True

CORNERS = {(0,0),(0,7),(7,0),(7,7)}

def cpu_choose_move(board, color: int) -> Optional[Tuple[int,int]]:
    """
    方針:
      1) 角が打てるなら最優先
      2) それ以外は「反転枚数が最大」の手
      3) 打てる手が無ければ None
    """
    moves = legal_moves(board, color)
    if not moves:
        return None
    
    for m in moves:
        if m in CORNERS:
            return m
        
    best = None
    best_gain = -1
    for r, c in moves:
        gain = len(flips_if_place(board, r, c, color))
        if gain > best_gain:
            best_gain = gain
            best = (r,c)
    return best