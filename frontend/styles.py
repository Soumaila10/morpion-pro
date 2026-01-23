import streamlit as st

def load_css():
    # Inject Tailwind CSS via CDN
    st.markdown("""
        <script src="https://cdn.tailwindcss.com"></script>
    """, unsafe_allow_html=True)
    
    # Custom Overrides for Streamlit Components (that act like Tailwind)
    st.markdown("""
    <style>
        /* NEON CYBERPALETTE VARS */
        :root {
            --neon-green: #00ffa3;
            --neon-pink: #d600ff;
            --neon-blue: #00d2ff;
            --dark-bg: #09090b; /* zinc-950 */
            --card-bg: #18181b; /* zinc-900 */
        }

        /* GLOBAL */
        .stApp {
            background-color: var(--dark-bg);
            color: #fff;
        }

        /* TAILWIND-LIKE UTILITIES APPLIED TO STREAMLIT ELEMENTS */
        
        /* Headers */
        h1 {
            color: transparent;
            background: linear-gradient(to right, var(--neon-green), var(--neon-blue));
            -webkit-background-clip: text;
            font-family: 'Inter', sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            font-weight: 800;
        }

        /* Buttons (Custom because st.button is hard to class) */
        div[data-testid="stButton"] button {
            background-color: transparent;
            border: 1px solid var(--neon-green);
            color: var(--neon-green);
            border-radius: 0.5rem; /* rounded-lg */
            padding: 0.5rem 1rem;
            font-weight: 600;
            transition: all 0.2s;
        }
        div[data-testid="stButton"] button:hover {
            background-color: var(--neon-green);
            color: black;
            box-shadow: 0 0 15px var(--neon-green);
            transform: translateY(-2px);
        }
        
        /* Inputs */
        div[data-baseweb="input"] {
            background-color: var(--card-bg) !important;
            border: 1px solid #27272a; /* zinc-800 */
            border-radius: 0.375rem; /* rounded-md */
            color: white;
        }
        
        /* Tabs */
        button[data-baseweb="tab"] {
            color: #a1a1aa; /* zinc-400 */
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: var(--neon-blue) !important;
            background-color: transparent !important;
            border-bottom: 2px solid var(--neon-blue) !important;
        }

        /* Game Board Buttons */
        div[data-testid="column"] button {
            background: #18181b !important;
            border: 1px solid #3f3f46;
            border-radius: 0.75rem; /* rounded-xl */
            color: white;
            font-size: 32px !important;
            height: 80px;
            box-shadow: inset 0 2px 4px 0 rgb(0 0 0 / 0.25);
            transition: all 0.2s;
        }
        div[data-testid="column"] button:hover {
             border-color: var(--neon-blue);
             box-shadow: 0 0 10px var(--neon-blue);
        }
        
        /* Expanders */
        .streamlit-expanderHeader {
            border: 1px solid #27272a;
            background: #18181b;
            color: #d4d4d8;
            border-radius: 0.5rem;
        }
        
        /* Toast */
        div[data-baseweb="toast"] {
             background-color: #18181b;
             border: 1px solid var(--neon-green);
        }
    </style>
    """, unsafe_allow_html=True)

# Helper for nice headers
def neon_header(title, subtitle=""):
    st.markdown(f"""
    <div class="mb-10 text-center">
        <h1 class="text-4xl md:text-6xl font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-green-400 to-blue-500 mb-2 drop-shadow-lg">
            {title}
        </h1>
        <p class="text-zinc-400 text-lg font-light tracking-widest uppercase">
            {subtitle}
        </p>
    </div>
    """, unsafe_allow_html=True)

def neon_card(title, content):
    st.markdown(f"""
    <div class="p-6 bg-zinc-900/80 backdrop-blur-md rounded-xl border border-zinc-800 hover:border-green-500/50 transition duration-300 shadow-lg mb-6 group">
        <h3 class="text-xl font-bold text-white mb-4 flex items-center gap-2 group-hover:text-green-400 transition-colors">
             <span class="w-2 h-2 rounded-full bg-green-400 animate-pulse"></span>
             {title}
        </h3>
        <div class="text-zinc-300 space-y-2">
            {content}
        </div>
    </div>
    """, unsafe_allow_html=True)

def neon_status(text, type="info"):
    colors = {
        "info": "text-blue-400 border-blue-500/30 bg-blue-900/10",
        "turn": "text-green-400 border-green-500/50 bg-green-900/20 shadow-[0_0_10px_rgba(0,255,163,0.1)]",
        "wait": "text-yellow-400 border-yellow-500/30 bg-yellow-900/10",
        "error": "text-red-400 border-red-500/50 bg-red-900/20"
    }
    c = colors.get(type, colors["info"])
    icon = "⏳" if type=="wait" else "🎮" if type=="turn" else "ℹ️"
    if type == "error": icon = "⚠️"
    
    st.markdown(f"""
    <div class="px-4 py-3 rounded-lg border {c} flex items-center gap-3 mb-4">
        <span class="text-xl">{icon}</span>
        <span class="font-medium tracking-wide">{text}</span>
    </div>
    """, unsafe_allow_html=True)

def neon_victory_banner(winner_name):
    st.markdown(f"""
    <div class="p-8 rounded-2xl bg-gradient-to-br from-zinc-900 to-black border-2 border-green-500 shadow-[0_0_40px_rgba(0,255,163,0.2)] text-center mb-8 relative overflow-hidden">
        <div class="absolute inset-0 bg-green-500/5 animate-pulse"></div>
        <h2 class="text-4xl font-black text-transparent bg-clip-text bg-gradient-to-r from-green-400 to-emerald-600 uppercase tracking-widest mb-2 relative z-10">
            🏆 Victoire 🏆
        </h2>
        <p class="text-2xl text-white relative z-10">
            Félicitations <strong class="text-green-400 drop-shadow-md">{winner_name}</strong> !
        </p>
    </div>
    """, unsafe_allow_html=True)
