import sys
import os

# Add parent to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.api.utils import check_victory

def test_3x3_victory():
    board = [
        ["X", "X", "X"],
        ["",  "",  ""],
        ["",  "",  ""]
    ]
    assert check_victory(board, 3) == "X", "Failed 3x3 row victory"
    print("3x3 Row Victory OK")

def test_5x5_victory_n4():
    # 5x5 grid, need 4 aligned
    board = [
        ["", "", "", "", ""],
        ["", "X", "X", "X", "X"], # 4 aligned
        ["", "", "", "", ""],
        ["", "", "", "", ""],
        ["", "", "", "", ""]
    ]
    assert check_victory(board, 5) == "X", "Failed 5x5 row victory (4 items)"
    
    board2 = [
        ["", "", "", "", ""],
        ["X", "X", "X", "", ""], # Only 3 aligned
        ["", "", "", "", ""],
        ["", "", "", "", ""],
        ["", "", "", "", ""]
    ]
    assert check_victory(board2, 5) == None, "Failed 5x5 no victory (3 items)"
    print("5x5 Logic OK")

def test_8x8_diagonal():
    board = [["" for _ in range(8)] for _ in range(8)]
    # Diagonal 4 items
    board[0][0] = "O"
    board[1][1] = "O"
    board[2][2] = "O"
    board[3][3] = "O"
    
    assert check_victory(board, 8) == "O", "Failed 8x8 diagonal victory"
    print("8x8 Diagonal OK")

if __name__ == "__main__":
    try:
        test_3x3_victory()
        test_5x5_victory_n4()
        test_8x8_diagonal()
        print("\nALL LOGIC TESTS PASSED successfully.")
    except AssertionError as e:
        print(f"\nTEST FAILED: {e}")
        exit(1)
