import streamlit as st

def load_css():
    st.markdown("""
    <style>
        /* PYTHON PALETTE */
        :root {
            --python-blue: #3776AB;
            --python-yellow: #FFD43B;
            --text-grey: #E0E0E0;
            --bg-dark: #0E1117;
            --glass-bg: rgba(55, 118, 171, 0.1);
            --border-color: rgba(255, 232, 115, 0.3);
        }

        /* GLOBAL FONTS & COLORS */
        html, body, [class*="css"] {
            font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            color: var(--text-grey);
        }

        /* HEADERS */
        h1, h2, h3 {
            background: -webkit-linear-gradient(45deg, var(--python-blue), var(--python-yellow));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800 !important;
        }

        /* BUTTONS (General) */
        div[data-testid="stButton"] button {
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            border: 1px solid var(--python-blue);
            color: white;
            border-radius: 8px;
            font-weight: 600;
            transition: all 0.3s ease;
        }
        div[data-testid="stButton"] button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(55, 118, 171, 0.4);
            border-color: var(--python-yellow);
        }
        div[data-testid="stButton"] button:active {
            transform: translateY(0);
        }

        /* GAME BOARD BUTTONS SPECIFIC */
        /* We try to target the board columns buttons specifically if possible, 
           or just rely on the general style which is already nice. 
           Let's make them bigger and square-ish. */
        
        div[data-testid="column"] button {
            height: 80px; /* Taller buttons for grid */
            width: 100%;
            font-size: 24px !important;
            background: rgba(255, 255, 255, 0.05); /* Glass for empty cells */
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        div[data-testid="column"] button:focus {
            border-color: var(--python-yellow);
            color: var(--python-yellow) !important; /* Highlight focus */
        }
        
        /* EXPANDER */
        .streamlit-expanderHeader {
            background-color: var(--glass-bg);
            border-radius: 8px;
            color: var(--python-blue) !important;
            font-weight: bold;
        }

        /* SUCCESS / INFO BOXES */
        div[data-testid="stNotification"] {
            border-radius: 12px;
            border-left: 5px solid var(--python-yellow);
            background-color: rgba(30, 30, 30, 0.8);
        }
        
        /* TABS */
        button[data-baseweb="tab"] {
            font-size: 16px;
            font-weight: bold;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            background-color: var(--glass-bg) !important;
            color: var(--python-yellow) !important;
            border-bottom-color: var(--python-yellow) !important;
        }

    </style>
    """, unsafe_allow_html=True)
