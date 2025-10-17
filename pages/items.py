import streamlit as st
from pathlib import Path
import re
import pandas as pd

st.set_page_config(page_title="Pokémon Items, TMs & HMs", layout="wide")
st.title("🧳 Pokémon Items, TMs & HMs")

# -------------------------------
# Load text file
base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "Items_TMs_HMs_PokemonHnS.txt"

if not file_path.exists():
    st.error(f"❌ File not found: {file_path}")
    st.stop()

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# -------------------------------
# Define section headers
sections = [
    "Evolution Items",
    "Hold items",
    "Misc Items",
    "Berries",
    "Key items",
    "TM's",
    "HM's",
]

# Split file into sections
pattern = r"(?=(" + "|".join(map(re.escape, sections)) + r"))"
parts = re.split(pattern, content)
parts = [p.strip() for p in parts if p.strip()]

data = {}
current = None
for part in parts:
    if part in sections:
        current = part
        data[current] = ""
    elif current:
        data[current] += part.strip() + "\n"

# -------------------------------
# Parse generic item sections
def parse_item_block_table(text: str):
    """Convert lines in 'Item - Description' format into a DataFrame."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    rows = []
    for line in lines:
        if " - " in line:
            item, desc = line.split(" - ", maxsplit=1)
            rows.append({"Item": item.strip(), "Location / Description": desc.strip()})
    return pd.DataFrame(rows)

# -------------------------------
# Parse TM/HM sections
def parse_tm_hm_block(text, kind):
    """Parse TM/HM lines in 'TM01 Move Location' format into a DataFrame."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    rows = []
    for line in lines:
        m = re.match(r"^(TM|HM)?\s*(\d+)\s+([A-Za-z0-9' .-]+)\s+(.+)$", line)
        if m:
            _, num, move, location = m.groups()
            rows.append({
                "Number": f"{kind.upper()}{num}",
                "Move": move.strip(),
                "Location": location.strip()
            })
    return pd.DataFrame(rows)

# -------------------------------
# Display all sections in tabs
tabs = st.tabs(sections)

for tab, section in zip(tabs, sections):
    with tab:
        st.markdown(f"### 📦 {section}")

        text_block = data.get(section, "").strip()
        if not text_block:
            st.warning("No data found.")
            continue

        # TM / HM handling
        if section in ["TM's", "HM's"]:
            df_tmhm = parse_tm_hm_block(text_block, kind="tm" if section == "TM's" else "hm")
            if not df_tmhm.empty:
                st.dataframe(df_tmhm, use_container_width=True, hide_index=True)
            else:
                st.info("No entries found.")
            continue

        # All other item sections (including Evolution Items)
        df_items = parse_item_block_table(text_block)
        if not df_items.empty:
            st.dataframe(df_items, use_container_width=True, hide_index=True)
        else:
            st.info("No entries found.")