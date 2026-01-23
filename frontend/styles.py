import streamlit as st

def load_css():
    st.markdown("""
    <style>
        /* NEON CYBERPALETTE */
        :root {
            --neon-green: #00ffa3;
            --neon-pink: #d600ff;
            --neon-blue: #00d2ff;
            --dark-bg: #050505;
            --card-bg: #111;
            --text-glow: 0 0 10px rgba(0, 255, 163, 0.5);
        }

        /* GLOBAL */
        .stApp {
            background-color: var(--dark-bg);
            color: #fff;
        }
        
        h1 {
            color: transparent;
            background: linear-gradient(90deg, var(--neon-green), var(--neon-blue));
            -webkit-background-clip: text;
            text-shadow: 0 0 20px rgba(0, 255, 163, 0.3);
            font-family: 'Courier New', monospace; /* Hacker style */
            text-transform: uppercase;
        }

        /* BUTTONS */
        div[data-testid="stButton"] button {
            background: transparent;
            border: 2px solid var(--neon-green);
            color: var(--neon-green);
            border-radius: 0px; /* Sharp edges */
            font-family: 'Courier New', monospace;
            font-weight: bold;
            transition: 0.2s;
            text-transform: uppercase;
            box-shadow: 0 0 5px var(--neon-green);
        }
        div[data-testid="stButton"] button:hover {
            background: var(--neon-green);
            color: black;
            box-shadow: 0 0 20px var(--neon-green);
        }
        
        /* INPUTS */
        div[data-baseweb="input"] {
            background-color: #111 !important;
            border: 1px solid #333;
            color: white;
        }
        
        /* TABS */
        button[data-baseweb="tab"] {
            color: #666;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: var(--neon-blue) !important;
            background-color: transparent !important;
            border-bottom: 2px solid var(--neon-blue) !important;
        }

        /* GAME BOARD BUTTONS */
        div[data-testid="column"] button {
            background: #1a1a1a;
            border: 1px solid #333;
            color: white;
            font-size: 32px !important;
            height: 80px;
            box-shadow: inset 0 0 10px #000;
        }
        
        /* XPANDER */
        .streamlit-expanderHeader {
            border: 1px solid #333;
            background: #111;
            color: #aaa;
        }
    </style>
    """, unsafe_allow_html=True)
