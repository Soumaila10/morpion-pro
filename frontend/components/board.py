import streamlit as st

def draw_board(size):
    # Initialize board state if not exists
    if "board" not in st.session_state:
        st.session_state.board = [[None for _ in range(size)] for _ in range(size)]

    # Draw the board
    for i in range(size):
        cols = st.columns(size)
        for j in range(size):
            # Key must be unique for each button
            btn_key = f"{i}-{j}"
            
            # Determine button label with Python Theme
            val = st.session_state.board[i][j]
            if val == "X":
                label = "🐍"
            elif val == "O":
                label = "🤖"
            else:
                label = " "
            
            # Button click
            # Disable button if game is over
            disabled = st.session_state.get("game_over", False) or (st.session_state.board[i][j] not in [None, ""])
            
            if cols[j].button(label, key=btn_key, disabled=disabled):
                if not disabled:
                    # Call API
                    import requests
                    import os
                    API_URL = os.getenv("API_URL", "http://localhost:8010")
                    if "API_URL" in st.secrets:
                        API_URL = st.secrets["API_URL"]
                    game_id = st.session_state.get("game_id")
                    if game_id:
                        try:
                            payload = {
                                "game_id": game_id,
                                "row": i,
                                "col": j,
                                "player": st.session_state.get("my_role", "X")
                            }
                            res = requests.post(f"{API_URL}/game/move", json=payload)
                            if res.status_code == 200:
                                data = res.json()
                                st.session_state.board = data["board"]
                                
                                # Check game over
                                if data.get("winner"):
                                    st.session_state["game_over"] = True
                                    st.session_state["winner"] = data["winner"]
                                    st.balloons()
                                elif data.get("status") == "finished":
                                    st.session_state["game_over"] = True
                                    st.session_state["winner"] = "Draw"
                                
                                st.rerun()
                        except Exception as e:
                            st.error(f"Erreur connexion: {e}")
                    else:
                        # Local only fallback
                        st.session_state.board[i][j] = "X"
                        st.rerun()
    
    return st.session_state.board
