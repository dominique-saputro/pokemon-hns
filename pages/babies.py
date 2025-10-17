import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Pokémon Breeding Methods", layout="wide")
st.title("🐣 Breeding Methods by Incense")

# -------------------------------
# Load file
base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "Breeding_PokemonHnS.txt"
if not file_path.exists():
    st.error(f"❌ File not found: {file_path}")
    st.stop()

# -------------------------------
# Parse the file
data = []
with open(file_path, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line or "->" not in line:
            continue
        pokemon, method = line.split("->", maxsplit=1)
        data.append({
            "Pokémon": pokemon.strip(),
            "Method": method.strip()
        })

df = pd.DataFrame(data)
if df.empty:
    st.warning("⚠️ No breeding data found.")
    st.stop()

# -------------------------------
# Detect incense type
def detect_incense(method: str) -> str:
    if "Lax Incense" in method:
        return "🌿 Lax Incense"
    elif "Sea Incense" in method:
        return "💧 Sea Incense"
    else:
        return "Other"

df["Incense"] = df["Method"].apply(detect_incense)

# Preserve custom order
incense_order = ["🌿 Lax Incense", "💧 Sea Incense", "Other"]
df["Incense"] = pd.Categorical(df["Incense"], categories=incense_order, ordered=True)

# -------------------------------
# Display grouped view
for incense_type in df["Incense"].cat.categories:
    subset = df[df["Incense"] == incense_type]
    if subset.empty:
        continue

    with st.expander(f"{incense_type}", expanded=True):
        for _, row in subset.iterrows():
            st.markdown(f"- **{row['Pokémon']}** → {row['Method']}")

# -------------------------------
st.markdown(f"**Total Pokémon listed:** {len(df)}")
