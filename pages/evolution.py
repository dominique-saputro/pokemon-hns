import re
import html
from pathlib import Path
import streamlit as st
from collections import defaultdict

def parse_evolutions(file_path: Path):
    import re
    from collections import defaultdict

    text = file_path.read_text(encoding="utf-8")

    evo_pairs = []
    for raw_line in text.splitlines():
        line = raw_line.strip().replace('\ufeff', '')
        if not line or "->" not in line or line.startswith("#"):
            continue
        line = re.sub(r'\s+', ' ', line).strip()

        # ✅ regex ignores "by" inside Pokémon names
        m = re.match(
            r'^(?P<base>.+?)\s*->\s*(?P<evolved>.+?)\s+(?:(?<=\s)by\s+)(?P<method>.+)$',
            line,
            flags=re.I,
        )
        if not m:
            continue

        base = m.group('base').strip()
        evolved = m.group('evolved').strip()
        method = m.group('method').strip()
        method = re.sub(r'\b(Level\s+)+', 'Level ', method, flags=re.I)

        evo_pairs.append((base, evolved, method))

    forward = defaultdict(list)
    backward = {}
    for base, evolved, method in evo_pairs:
        forward[base].append((evolved, method))
        backward[evolved] = base

    # All Pokémon mentioned
    all_nodes = set(forward.keys()) | set(backward.keys())
    roots = [n for n in forward.keys() if n not in backward]

    chains = []

    def build_chain(prefix, current):
        """Walk down from current Pokémon, detecting branches anywhere."""
        evos = forward.get(current, [])

        # if no evolution
        if not evos:
            prefix.append((current, None))
            chains.append({"type": "linear", "prefix": prefix[:]})
            return

        # if multiple evolutions (branch)
        if len(evos) > 1:
            prefix.append((current, None))
            chains.append({"type": "branch", "prefix": prefix[:], "branches": evos})
            return

        # exactly one evolution
        evolved, method = evos[0]
        prefix.append((current, method))

        # ⚡ check if next node will branch — if yes, handle it
        next_evos = forward.get(evolved, [])
        if len(next_evos) > 1:
            prefix.append((evolved, None))
            chains.append({"type": "branch", "prefix": prefix[:], "branches": next_evos})
            return
        else:
            # keep going deeper linearly
            build_chain(prefix, evolved)

    for root in roots:
        build_chain([], root)
        
    return chains




# ---------------- Streamlit rendering ----------------

st.set_page_config(page_title="Pokémon Evolutions", layout="wide")
st.title("🧬 Pokémon Evolution Lines")

base = Path(__file__).resolve().parent.parent
evo_path = base / "data" / "Evolutions_Breeding_PokemonHnS.txt"

if not evo_path.exists():
    st.error(f"❌ Evolution file not found at: {evo_path}")
    st.stop()

chains = parse_evolutions(evo_path)

# search
search = st.text_input("Search Pokémon").strip().lower()
if search:
    filtered = []
    for c in chains:
        names = [n for (n,_) in c["prefix"]]
        if c["type"] == "branch":
            names += [b for (b,_) in c["branches"]]
        if any(search in name.lower() for name in names):
            filtered.append(c)
else:
    filtered = chains

cols = st.columns(3)
for idx, c in enumerate(filtered):
    col = cols[idx % 3]
    with col:
        if c["type"] == "branch":
            prefix = c["prefix"]
            branches = c["branches"]

            # escape text for HTML safety
            prefix_html = "".join(
                f"<div style='color:#fff;font-weight:600;margin:6px 0;'>{html.escape(name)}</div>"
                + (f"<div style='color:#aaa;font-size:0.85em;margin:4px 0;'>⬇️ {html.escape(method)}</div>" if method else "")
                for name, method in prefix
            )

            branch_html = "".join(
                "<div style='display:flex;flex-direction:column;align-items:center;margin:0 10px;'>"
                f"<div style='color:#aaa;font-size:0.8em;margin-bottom:4px;'>{html.escape(method or '')}</div>"
                f"<div style='color:#fff;font-weight:600;'>{html.escape(evo)}</div>"
                "</div>"
                for evo, method in branches
            )

            body_html = (
                f"{prefix_html}"
                f"<div style='color:#aaa;font-size:0.8em;margin-top:6px;'>⬇️</div>"
                f"<div style='display:flex;justify-content:center;align-items:flex-start;flex-wrap:wrap;margin-top:8px;'>{branch_html}</div>"
            )

        else:
            prefix = c["prefix"]
            body_html = "".join(
                f"<div style='color:#fff;font-weight:600;margin:6px 0;'>{html.escape(name)}</div>"
                + (f"<div style='color:#aaa;font-size:0.85em;margin:4px 0;'>⬇️ {html.escape(method)}</div>" if method else "")
                for name, method in prefix
            )

        card_html = (
            "<div style='border:1px solid #444;border-radius:12px;padding:18px;margin-bottom:20px;"
            "background-color:#1e1e1e;box-shadow:0 2px 10px rgba(0,0,0,0.5);text-align:center;'>"
            f"{body_html}</div>"
        )

        st.markdown(card_html, unsafe_allow_html=True)
