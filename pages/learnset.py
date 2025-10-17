import json
from pathlib import Path
import streamlit as st
import re

# Pre-defined colors
MOVE_TYPE_COLORS = {
    "normal": "#A8A77A",
    "fire": "#EE8130",
    "water": "#6390F0",
    "electric": "#F7D02C",
    "grass": "#7AC74C",
    "ice": "#96D9D6",
    "fighting": "#C22E28",
    "poison": "#A33EA1",
    "ground": "#E2BF65",
    "flying": "#A98FF3",
    "psychic": "#F95587",
    "bug": "#A6B91A",
    "rock": "#B6A136",
    "ghost": "#735797",
    "dragon": "#6F35FC",
    "dark": "#705746",
    "steel": "#B7B7CE",
    "fairy": "#D685AD",
}

def load_moves_data(json_path: Path):
    """Load move → type mapping from JSON."""
    with open(json_path, "r", encoding="utf-8") as f:
        moves = json.load(f)
    d = {}
    for m in moves:
        name = m.get("ename", "").strip().lower()
        t = m.get("type", "").strip().lower()
        if name and t:
            d[name] = t
    return d

def move_badge(move, mtype):
    color = MOVE_TYPE_COLORS.get(mtype, MOVE_TYPE_COLORS["normal"])
    return f"""
    <span style="
        background-color:{color};
        color:white;
        padding:4px 8px;
        border-radius:10px;
        font-size:0.9em;
        display:inline-block;
        min-width:80px;
        text-align:center;
    ">
        {move}
    </span>
    """

def parse_learnsets(file_path: Path):
    text = file_path.read_text(encoding="utf-8")
    blocks = re.split(r'\n(?=[A-Z][a-zA-Z0-9]+(?:\s[A-Za-z0-9]+)*\n)', text)
    data = {}
    for block in blocks:
        lines = [l.strip() for l in block.splitlines() if l.strip()]
        if not lines:
            continue
        pokemon = lines[0]
        moves = []
        for line in lines[1:]:
            m = re.match(r'- Lv (\d+):\s*(.+)', line)
            if m:
                lvl, mv = m.groups()
                moves.append((int(lvl), mv.strip()))
        data[pokemon] = sorted(moves, key=lambda x: x[0])
    return data

def main():
    st.set_page_config(page_title="Pokémon Learnsets", layout="wide")
    st.title("⚔️ Pokémon Learnsets")

    base = Path(__file__).resolve().parent.parent
    learn_path = base / "data" / "Learnsets_PokemonHnS.txt"
    moves_json = base / "data" / "moves.json"  # assume you placed it here

    if not learn_path.exists():
        st.error("❌ Learnsets file not found.")
        return
    if not moves_json.exists():
        st.error("❌ Moves data not found. Place moves.json in data/ folder.")
        return

    move_to_type = load_moves_data(moves_json)
    learnsets = parse_learnsets(learn_path)

    search = st.text_input("Search Pokémon", "")
    filtered = {p: mv for p, mv in learnsets.items() if search.lower() in p.lower()}

    cols = st.columns(3)

    # --- Display cards ---
    for idx, (pokemon, moves) in enumerate(filtered.items()):
        col = cols[idx % 3]
        with col:
            # Full bordered card container
            st.markdown(
                f"""
                <h3 style="margin-top:0; color:#fff;">{pokemon}</h3>
                    <div style="display:flex; justify-content:space-between; font-weight:600; 
                                border-bottom:1px solid #666; margin-bottom:6px; color:#ddd;">
                        <div style="width:30%;">Level</div>
                        <div style="width:70%;">Move</div>
                    </div>
                """,
                unsafe_allow_html=True,
            )

            if not moves:
                st.markdown("<i style='color:#aaa;'>No moves found.</i>", unsafe_allow_html=True)
            else:
                for lvl, mv in moves:
                    mtype = move_to_type.get(mv.lower(), "normal")
                    badge = move_badge(mv, mtype)
                    st.markdown(
                        f"""
                        <div style="display:flex; justify-content:space-between; margin:3px 0;">
                            <div style="width:30%; color:#bbb;">Lv {lvl}</div>
                            <div style="width:70%;">{badge}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        # close the card
        st.markdown("</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
