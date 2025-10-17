import streamlit as st
import pandas as pd
from pathlib import Path
import re

@st.cache_data(show_spinner=False)
def parse_encounters_combined(file_path):
    data = []
    area = None
    time = "Any"
    method = None

    with open(file_path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("-"):
                continue

            if ":" not in line and not line.startswith("Slot"):
                m = re.match(r"^(?P<area>.+?)(?:\s*—\s*(?P<time>\w+))?$", line)
                if m:
                    area = m.group("area").strip()
                    time = (m.group("time") or "Any").strip()
                else:
                    area = line
                    time = "Any"
                continue

            if line.endswith(":") and not line.startswith("Slot"):
                method = line.replace(":", "").strip()
                continue

            m = re.match(r"Slot\s+\d+:\s+([A-Za-z0-9♀♂'’\-\s]+)\s+L(\d+)(?:-(\d+))?\s+—\s+(\d+)%", line)
            if m and area and method:
                pokemon, lvl1, lvl2, chance = m.groups()
                lvl = lvl1 if not lvl2 else f"{lvl1}-{lvl2}"
                data.append({
                    "Area": area,
                    "Time": time,
                    "Category": method,
                    "Pokemon": pokemon.strip(),
                    "Level": lvl,
                    "Chance (%)": int(chance)
                })

    df = pd.DataFrame(data)
    if df.empty:
        return df

    # -------------------------------
    # 1️⃣ Remember original area order
    area_order = df["Area"].drop_duplicates().tolist()

    # 2️⃣ Group and sum chances
    df = (
        df.groupby(["Area", "Time", "Category", "Pokemon", "Level"], as_index=False)
        .agg({"Chance (%)": "sum"})
    )

    # -------------------------------
    # 3️⃣ Convert Area to categorical to preserve file order
    df["Area"] = pd.Categorical(df["Area"], categories=area_order, ordered=True)

    # 4️⃣ Convert Category to categorical for custom order
    category_order = [
        "Land",
        "Water",
        "Rock Smash / Headbutt",
        "Fishing — Old Rod",
        "Fishing — Good Rod",
        "Fishing — Super Rod"
    ]
    df["Category"] = pd.Categorical(df["Category"], categories=category_order, ordered=True)

    # -------------------------------
    # 5️⃣ Sort by Area (original), Time, Category (custom), Chance descending
    df = df.sort_values(
        ["Area", "Time", "Category", "Chance (%)"],
        ascending=[True, True, True, False]
    )

    return df




# ---------- Streamlit UI ----------
st.set_page_config(page_title="Pokémon Encounters", layout="wide")
st.title("📘 Pokémon Encounters")

base_dir = Path(__file__).resolve().parent.parent
data_path = base_dir / "data" / "Encounters_PokemonHnS.txt"

if not data_path.exists():
    st.error(f"❌ File not found: {data_path}")
    st.stop()

df = parse_encounters_combined(data_path)

if df.empty:
    st.warning("⚠️ No encounter data parsed.")
    st.stop()

# Sidebar filters (no category filter)
st.sidebar.header("Filters")
areas = st.sidebar.multiselect("Area", df["Area"].unique())
pokes = st.sidebar.multiselect("Pokémon", sorted(df["Pokemon"].unique()))

filtered = df.copy()
if areas:
    filtered = filtered[filtered["Area"].isin(areas)]
if pokes:
    filtered = filtered[filtered["Pokemon"].isin(pokes)]

# ---------- Fast summary view ----------
if len(filtered) > 100:
    st.info("⚡ Large dataset detected — showing fast summary view.")

    grouped = filtered.groupby(["Area", "Time", "Category"])
    summary_lines = []

    for (area, time, category), group in grouped:
        summary_lines.append(f"**📍 {area} — {time} — 🗺️ {category}**")
        for _, row in group.iterrows():
            summary_lines.append(f"- {row['Pokemon']} L{row['Level']} — {row['Chance (%)']}%")
        summary_lines.append("")  # empty line for spacing

    st.markdown("\n".join(summary_lines))
else:
    # Detailed view identical to your previous version
    for area in filtered["Area"].unique():
        area_df = filtered[filtered["Area"] == area]
        with st.expander(f"📍 {area}", expanded=False):
            times = sorted(area_df["Time"].unique())
            time_tabs = st.tabs(times)

            for tab, time in zip(time_tabs, times):
                with tab:
                    time_df = area_df[area_df["Time"] == time]
                    for cat in time_df["Category"].unique():
                        cat_df = time_df[time_df["Category"] == cat]
                        st.markdown(f"#### 🗺️ {cat}")
                        st.dataframe(
                            cat_df[["Pokemon", "Level", "Chance (%)"]]
                            .reset_index(drop=True),
                            use_container_width=True,
                            hide_index=True,
                        )

st.markdown(f"**Total entries shown:** {len(filtered)}")
