def check_victory(board, size):
    """
    Checks if there is a winner on the board.
    Rules:
    - 3x3 -> 3 aligned
    - 5x5 -> 4 aligned
    - 8x8 -> 4 aligned
    Returns 'X', 'O' or None.
    """
    target = 3 if size == 3 else 4
    
    rows = len(board)
    cols = len(board[0])

    # Helper function to check sequence starting at r, c with delta dr, dc
    def check_line(r, c, dr, dc):
        player = board[r][c]
        if not player:
            return None
        
        for k in range(1, target):
            nr, nc = r + k*dr, c + k*dc
            if not (0 <= nr < rows and 0 <= nc < cols):
                return None
            if board[nr][nc] != player:
                return None
        return player

    for r in range(rows):
        for c in range(cols):
            if board[r][c] == "" or board[r][c] is None:
                continue

            # Check all 4 directions from this cell:
            # Horizontal (0, 1)
            # Vertical (1, 0)
            # Diagonal Main (1, 1)
            # Diagonal Anti (1, -1)
            
            # Optimization: only check if enough space remains
            can_h = c + target <= cols
            can_v = r + target <= rows
            
            if can_h and check_line(r, c, 0, 1): return board[r][c]
            if can_v and check_line(r, c, 1, 0): return board[r][c]
            if can_h and can_v and check_line(r, c, 1, 1): return board[r][c]
            if can_v and c - target + 1 >= 0 and check_line(r, c, 1, -1): return board[r][c]
            
    return None

def is_board_full(board):
    return all(cell != "" for row in board for cell in row)
