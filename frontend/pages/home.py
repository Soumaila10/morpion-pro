import streamlit as st
import requests
import os
import datetime
import random
import extra_streamlit_components as stx

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8010")
# Attempt to read from Streamlit Secrets if env var not set (fallback)
# but os.getenv usually catches standard env vars.
if "API_URL" in st.secrets:
    API_URL = st.secrets["API_URL"]

st.set_page_config(page_title="Morpion Pro", page_icon="🐍", layout="centered")

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from frontend.styles import load_css, neon_header, neon_card
load_css()


def select_board_size(cookie_manager):
    # Fancy Tailwind Header
    neon_header("Morpion Pro", "L'expérience Ultimate")
    
    # Try to recover session from cookie if not already logged in
    # Prevent auto-login if user just logged out
    if "username" not in st.session_state and not st.session_state.get("just_logged_out"):
        # Give it a small delay? No, get() is usually fine if component loaded.
        cookie_user = cookie_manager.get(cookie="morpion_user")
        if cookie_user:
            st.session_state["username"] = cookie_user
            st.toast(f"👋 Re-bonjour {cookie_user} (Session restaurée)")
            st.rerun()
    
    with st.expander("📖 Comment jouer ? (Règles)"):
        st.markdown("""
        <div class="space-y-4 text-sm text-zinc-300">
            <div class="flex items-start gap-3">
                <div class="p-2 bg-zinc-800 rounded-lg">🎯</div>
                <div>
                    <strong class="text-white block">But du jeu</strong>
                    Alignez vos symboles avant l'adversaire.
                </div>
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-3 gap-2">
                <div class="p-3 bg-zinc-800 rounded border border-zinc-700">
                    <strong class="text-green-400">3x3</strong><br>3 alignés
                </div>
                <div class="p-3 bg-zinc-800 rounded border border-zinc-700">
                    <strong class="text-blue-400">5x5</strong><br>4 alignés
                </div>
                <div class="p-3 bg-zinc-800 rounded border border-zinc-700">
                    <strong class="text-pink-400">8x8</strong><br>4 alignés
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    


    # Auth System
    if "username" not in st.session_state:
        st.info("💡 Nouveau ? Jouez immédiatement sans compte !")
        if st.button("👤 Continuer en tant qu'Invité", type="primary"):
             guest_name = f"Invité_{random.randint(1000, 9999)}"
             st.session_state["username"] = guest_name
             st.session_state["is_guest"] = True
             st.success(f"Bienvenue {guest_name} !")
             st.rerun()

        st.markdown("---")
        st.write("Ou connectez-vous pour sauvegarder votre historique :")
        
        tab1, tab2 = st.tabs(["Connexion", "Inscription"])
        
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Nom d'utilisateur")
                password = st.text_input("Mot de passe", type="password")
                submit_login = st.form_submit_button("Se connecter")
                
                if submit_login:
                    try:
                        res = requests.post(f"{API_URL}/auth/login", json={"username": username, "password": password})
                        if res.status_code == 200:
                            st.session_state["username"] = username
                            st.session_state["just_logged_out"] = False # Reset flag
                            
                            # Set Cookie (5 minutes)
                            expires = datetime.datetime.now() + datetime.timedelta(minutes=5)
                            cookie_manager.set("morpion_user", username, expires_at=expires)
                            
                            st.success(f"Bienvenue {username} !")
                            st.rerun()
                        else:
                            st.error(res.json().get("detail", "Erreur de connexion"))
                    except Exception as e:
                        st.error(f"Erreur serveur: {e}")
                        if 'res' in locals():
                            st.warning(f"Status Details: {res.status_code}")
                            with st.expander("Voir le contenu de la réponse"):
                                st.code(res.text)

        with tab2:
            with st.form("register_form"):
                new_user = st.text_input("Choisir un nom d'utilisateur")
                new_pass = st.text_input("Choisir un mot de passe", type="password")
                submit_reg = st.form_submit_button("S'inscrire")
                
                if submit_reg:
                    try:
                        res = requests.post(f"{API_URL}/auth/register", json={"username": new_user, "password": new_pass})
                        if res.status_code == 200:
                            st.success("Compte créé ! Connectez-vous maintenant.")
                        else:
                            try:
                                detail = res.json().get("detail")
                                if isinstance(detail, list):
                                    error_msg = ""
                                    for err in detail:
                                        msg = err.get("msg", "")
                                        error_msg += f"⚠️ {msg}\n"
                                    st.error(error_msg.strip())
                                else:
                                    st.error(detail)
                            except:
                                st.error(f"Erreur: {res.text}")
                    except Exception as e:
                        st.error(f"Erreur serveur: {e}")
        return None 

    # Authenticated View
    st.sidebar.write(f"👤 Connecté en tant que **{st.session_state['username']}**")
    if st.sidebar.button("Se déconnecter"):
        try:
            cookie_manager.delete("morpion_user")
        except:
            pass
        st.session_state["just_logged_out"] = True
        del st.session_state["username"]
        if "game_id" in st.session_state: del st.session_state["game_id"]
        st.rerun()

    if st.session_state.get("logout_clicked"):
        # Prevent auto-relogin loops
        del st.session_state["logout_clicked"]
        st.rerun()

    tab_create, tab_join = st.tabs(["🆕 Créer une partie", "🤝 Rejoindre"])
    
    with tab_create:
        with st.form("game_setup"):
            size = st.selectbox("Taille du plateau :", [3, 5, 8])
            mode_label = st.radio("Mode de jeu :", ["Solo (vs IA)", "Multijoueur (En ligne)"])
            mode = "solo" if "Solo" in mode_label else "multiplayer"
            
            st.write(f"Joueur 1 : **{st.session_state['username']}**")
            submitted = st.form_submit_button("Créer")
            if submitted:
                try:
                    payload = {
                        "size": size, 
                        "player1": st.session_state['username'],
                        "mode": mode
                    }
                    response = requests.post(f"{API_URL}/game/create", json=payload)
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state["game_id"] = data["game_id"]
                        st.session_state["size"] = size
                        st.session_state["my_role"] = "X"
                        st.success(f"Partie créée ! Code: {data['game_id']}")
                        st.rerun()
                    else: st.error(response.text)
                except Exception as e: st.error(f"Erreur: {e}")

    with tab_join:
        with st.form("join_game"):
            game_id_input = st.text_input("Code de la partie (ID)")
            join_btn = st.form_submit_button("Rejoindre")
            if join_btn:
                try:
                    res = requests.post(f"{API_URL}/game/join", json={"game_id": game_id_input, "player_username": st.session_state['username']})
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state["game_id"] = data["game_id"]
                        st.session_state["size"] = data["size"]
                        st.session_state["my_role"] = "O"
                        st.session_state["player2"] = st.session_state['username']
                        st.success("Rejoint avec succès !")
                        st.rerun()
                    else: st.error(res.json().get("detail", "Erreur"))
                except Exception as e: st.error(f"Erreur: {e}")

    return size

if __name__ == "__main__":
    # Init cookie manager globally
    cookie_manager = stx.CookieManager()

    if "game_id" not in st.session_state:
        # Pass manager to helper
        size = select_board_size(cookie_manager)
    else:
        st.write(f"Partie en cours... (ID: `{st.session_state['game_id']}`)")
        
        # Add parent dir to path to allow import
        import sys
        import os
        import time
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
        
        from frontend.components.board import draw_board

        # POLL GAME STATE
        try:
            state_res = requests.get(f"{API_URL}/game/{st.session_state['game_id']}")
            if state_res.status_code == 200:
                game_state = state_res.json()
                st.session_state.board = game_state["board"]
                st.session_state["players_info"] = game_state["players"]
                
                # Check status
                if game_state["status"] == "waiting":
                    st.info("⏳ En attente d'un adversaire... Partagez l'ID ci-dessus.")
                    if st.button("Rafraîchir"): st.rerun()
                    time.sleep(3)
                    st.rerun()
                    
                else:
                    # Sync Board
                    st.session_state.board = game_state["board"]
                    is_my_turn = (game_state["turn"] == st.session_state.get("username"))
                    
                    if game_state.get("winner"):
                         st.session_state["game_over"] = True
                         st.session_state["winner"] = game_state["winner"]
                    
                    if not is_my_turn and not st.session_state.get("game_over"):
                         st.warning(f"🤔 Tour de {game_state['turn']}... (Actualisation auto)")
                         time.sleep(2)
                         st.rerun()
                    
                    if is_my_turn:
                        st.success("🟢 C'est à vous de jouer !")

            else:
                st.error("Erreur sync état jeu.")
        except Exception as e:
            pass # Silent fail on poll
            
        draw_board(st.session_state['size'])
        
        # Game Over Message
        if st.session_state.get("game_over"):
            winner_symbol = st.session_state.get("winner")
            if winner_symbol == "Draw":
                st.warning("🏁 Match Nul ! Personne n'a gagné.")
            else:
                players = st.session_state.get("players_info", {})
                winner_name = players.get("player1") if winner_symbol == "X" else players.get("player2")
                if not winner_name: winner_name = f"Joueur {winner_symbol}"
                
                st.success(f"🎉 Félicitations ! {winner_name} a gagné !")
                
        st.markdown("---")
        
        # Controls
        c1, c2, c3 = st.columns(3)
        
        with c1:
            if st.button("⬅️ Annuler le coup"):
                try:
                    res = requests.post(f"{API_URL}/game/undo", json={"game_id": st.session_state["game_id"]})
                    if res.status_code == 200:
                        data = res.json()
                        st.session_state.board = data["board"]
                        st.session_state["game_over"] = False 
                        st.session_state["winner"] = None
                        st.rerun()
                except Exception as e:
                    st.error(f"Erreur: {e}")

        with c2:
            if st.button("🔄 Nouvelle Partie"):
                # Clear relevant keys but KEEP USERNAME
                for key in ["board", "game_id", "game_over", "winner"]:
                    if key in st.session_state:
                         del st.session_state[key]
                st.rerun()
                
        with c3:
            if st.button("🚪 Quitter"):
                # Only leave game, do NOT logout
                for key in ["board", "game_id", "game_over", "winner"]:
                    if key in st.session_state:
                         del st.session_state[key]
                st.rerun()
