import copy
from .utils import check_victory, is_board_full

def get_best_move(board, size, ai_player="O"):
    """
    Returns the best move (row, col) for the AI.
    Adapts depth based on board size.
    """
    # Adaptive depth
    if size == 3:
        max_depth = 9
    elif size == 5:
        max_depth = 3
    else:
        max_depth = 1

    best_score = -float("inf")
    best_move = None
    
    # Simple heuristic to center start if empty (optimization)
    center = size // 2
    if board[center][center] == "":
        return (center, center)

    for i in range(size):
        for j in range(size):
            if board[i][j] == "":
                # Try move
                board[i][j] = ai_player
                score = minimax(board, 0, False, size, max_depth, -float("inf"), float("inf"), ai_player)
                board[i][j] = "" # Undo
                
                if score > best_score:
                    best_score = score
                    best_move = (i, j)
    
    return best_move

def minimax(board, depth, is_maximizing, size, max_depth, alpha, beta, ai_player):
    opponent = "X" if ai_player == "O" else "O"
    winner = check_victory(board, size)
    
    if winner == ai_player:
        return 10 - depth
    if winner == opponent:
        return -10 + depth
    if is_board_full(board) or depth == max_depth:
        return 0 # Heuristic evaluation could be added here for non-terminal states

    if is_maximizing:
        max_eval = -float("inf")
        for i in range(size):
            for j in range(size):
                if board[i][j] == "":
                    board[i][j] = ai_player
                    eval = minimax(board, depth + 1, False, size, max_depth, alpha, beta, ai_player)
                    board[i][j] = ""
                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha:
                        break
        return max_eval
    else:
        min_eval = float("inf")
        for i in range(size):
            for j in range(size):
                if board[i][j] == "":
                    board[i][j] = opponent
                    eval = minimax(board, depth + 1, True, size, max_depth, alpha, beta, ai_player)
                    board[i][j] = ""
                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha:
                        break
        return min_eval
