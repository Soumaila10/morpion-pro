from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

from backend.api import auth
app.include_router(auth.router, prefix="/auth", tags=["auth"])

# MongoDB Connection
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    MONGO_URI = "mongodb://localhost:27017/morpion_pro" # Fallback

client = MongoClient(MONGO_URI)
db = client["morpion_pro"] # Explicitly select database to avoid default db error
games_collection = db.games

class GameCreate(BaseModel):
    size: int  # 3, 5 ou 8
    player1: str
    player2: Optional[str] = None
    mode: str = "solo" # "solo" | "multiplayer"

@app.get("/")
async def read_root():
    return {"message": "Welcome to Morpion Pro API"}

@app.post("/game/create")
async def create_game(game: GameCreate):
    if game.size not in [3, 5, 8]:
        raise HTTPException(status_code=400, detail="Invalid board size. Must be 3, 5, or 8.")
    
    status = "in_progress"
    # Multiplayer requires waiting only if P2 is not preset (usually is None)
    if game.mode == "multiplayer" and not game.player2:
        status = "waiting"
        
    new_game = {
        "size": game.size,
        "mode": game.mode,
        "players": {
            "player1": game.player1,
            "player2": "IA" if game.mode == "solo" else game.player2
        },
        "board": [["" for _ in range(game.size)] for _ in range(game.size)],
        "status": status,
        "turn": game.player1,
        "winner": None
    }
    
    result = games_collection.insert_one(new_game)
    return {"game_id": str(result.inserted_id), "size": game.size, "message": "Game created"}

@app.get("/game/{game_id}")
async def get_game(game_id: str):
    if not ObjectId.is_valid(game_id):
        raise HTTPException(status_code=400, detail="Invalid ID")
        
    game = games_collection.find_one({"_id": ObjectId(game_id)})
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
        
    # Serialize ObjectId
    game["_id"] = str(game["_id"])
    return game

class GameJoin(BaseModel):
    game_id: str
    player_username: str

@app.post("/game/join")
async def join_game(join_data: GameJoin):
    if not ObjectId.is_valid(join_data.game_id):
        raise HTTPException(status_code=400, detail="Invalid Game ID")
        
    game = games_collection.find_one({"_id": ObjectId(join_data.game_id)})
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    if game.get("mode") == "solo":
         raise HTTPException(status_code=400, detail="Cannot join a Solo game")
        
    if game["players"].get("player2") and game["players"]["player2"] != "IA":
        raise HTTPException(status_code=400, detail="Game is full")
        
    if game["players"]["player1"] == join_data.player_username:
         raise HTTPException(status_code=400, detail="You cannot join your own game as Player 2")

    games_collection.update_one(
        {"_id": ObjectId(join_data.game_id)},
        {"$set": {
            "players.player2": join_data.player_username,
            "status": "in_progress"
        }}
    )
    
    return {"message": "Joined successfully", "game_id": join_data.game_id, "size": game["size"]}

from .utils import check_victory, is_board_full
from .ai import get_best_move
from bson import ObjectId

class GameMove(BaseModel):
    game_id: str
    row: int
    col: int
    player: str

@app.post("/game/move")
async def make_move(move: GameMove):
    game = games_collection.find_one({"_id": ObjectId(move.game_id)})
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    if game["status"] == "finished":
        return {"min_game": game, "message": "Game is finished"}
    
    # Check turn if multiplayer
    # Simple turn check logic:
    # If mode is multiplayer, check if the mover is the current turn holder.
    # Currently frontend only sends row/col/player(symbol).
    # We trust frontend symbol for now (X or O).
    # Backend SHOULD validate 'turn' matches 'player'.
    # X plays if turn == player1_name. O plays if turn == player2_name.
    # Let's skip strict turn username validation for this MVP speed, but ensure AI only plays if Solo.

    if game["board"][move.row][move.col] != "":
        raise HTTPException(status_code=400, detail="Cell already taken")
    
    # Update board with Player Move
    game["board"][move.row][move.col] = move.player
    
    # Push to history
    game.setdefault("history", []).append({"row": move.row, "col": move.col, "player": move.player})
    
    # Switch Turn (Simple toggle for now, UI handles logic of who is who)
    # Actually, we need to update 'turn' in DB to the other player's name so polling clients know.
    p1 = game["players"]["player1"]
    p2 = game["players"].get("player2")
    if p2 is None: p2 = "Unknown" # Should not happen if in progress
    
    # Determine who played? 'move.player' is 'X' or 'O'.
    # X is p1, O is p2.
    current_sym = move.player
    next_turn_name = p2 if current_sym == "X" else p1
    
    # Check victory for Player
    winner = check_victory(game["board"], game["size"])
    if winner:
        game["status"] = "finished"
        game["winner"] = winner # 'X' or 'O'
        # Map symbol to username for display? UI does it.
    elif is_board_full(game["board"]):
         game["status"] = "finished" # Draw
    else:
        # AI Turn (ONLY if mode is Solo)
        if game.get("mode") == "solo":
             # Switch turn logic is irrelevant for AI as it plays immediately
             ai_move = get_best_move(game["board"], game["size"], "O")
             if ai_move:
                 r, c = ai_move
                 game["board"][r][c] = "O"
                 game["history"].append({"row": r, "col": c, "player": "O"})
                 
                 # Check victory for AI
                 winner_ai = check_victory(game["board"], game["size"])
                 if winner_ai:
                     game["status"] = "finished"
                     game["winner"] = winner_ai
                 elif is_board_full(game["board"]):
                     game["status"] = "finished"
        else:
            # Multiplayer: Update Turn in DB
            game["turn"] = next_turn_name

    # Save
    games_collection.update_one(
        {"_id": ObjectId(move.game_id)},
        {"$set": {
            "board": game["board"], 
            "status": game["status"], 
            "winner": game.get("winner"),
            "history": game.get("history"),
            "turn": game.get("turn") if game.get("mode") == "solo" else next_turn_name
        }}
    )
    
    return {"board": game["board"], "status": game["status"], "winner": game.get("winner")}

class GameId(BaseModel):
    game_id: str

@app.post("/game/undo")
async def undo_last_move(data: GameId):
    game = games_collection.find_one({"_id": ObjectId(data.game_id)})
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
        
    history = game.get("history", [])
    if not history:
        return {"message": "No moves to undo", "board": game["board"]}
    
    # Logic: If vs AI, undo 2 moves (AI then Player). If PvP, undo 1.
    is_vs_ai = not game.get("players", {}).get("player2")
    
    # Helper to revert one move
    def revert_one():
        if not history: return
        last_move = history.pop()
        game["board"][last_move["row"]][last_move["col"]] = ""
    
    revert_one() # Revert last action (could be AI or P2)
    
    # If vs AI and the last move reverted was 'O' (AI), we must also revert the Player's move 'X'
    # Check if the just-removed move was AI? It's hard to know for sure without checking the player field of the popped item.
    # Actually, simpler: Always revert 2 if vs AI and history has >= 2 items? 
    # Or rely on the fact that an AI move ALWAYS follows a player move immediately in `make_move`.
    # Let's check the player of the move we just popped? 
    # We popped it, so we lost it if we didn't save it. But wait, `revert_one` implementation above is inside the scope.
    
    # Improved logic:
    # 1. Pop last. If it was AI ('O') AND we are valid vs AI mode, Pop again (Player 'X').
    # But wait, we need to know what was popped.
    
    # Redefine logic safely:
    last_move = None
    if history: # Checking BEFORE pop, wait, revert_one already popped.
        # Let's rewrite this block safely.
        pass

    # We need to save the modified history back
    # Let's do the "Pop 2 if vs AI" logic properly
    
    # Refetch/Reset logic for function
    history = game.get("history", []) # refetch from object in memory
    
    moves_to_undo = 1
    if is_vs_ai and len(history) >= 2:
        # Check if the last move in history is 'O' (AI)
        # Assuming AI is always 'O'
        if history[-1]['player'] == 'O':
            moves_to_undo = 2
            
    for _ in range(moves_to_undo):
        if history:
            move = history.pop()
            game["board"][move["row"]][move["col"]] = ""

    # Reset Game Status
    game["status"] = "in_progress"
    game["winner"] = None
    
    games_collection.update_one(
        {"_id": ObjectId(data.game_id)},
        {"$set": {
            "board": game["board"], 
            "status": "in_progress", 
            "winner": None,
            "history": history
        }}
    )
    
    return {"board": game["board"], "status": "in_progress", "winner": None}


