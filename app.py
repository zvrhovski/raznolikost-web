import streamlit as st

EPS = 1e-6
NATURA_LABEL = "Pašnjak (Natura 2000)"

def fmt_pct(x: float) -> str:
    return f"{x:.2f}%"

def evaluate_general_rule(total, items):
    positive_items = [(n, a) for n, a in items if a > EPS]
    positive_items.sort(key=lambda x: x[1], reverse=True)

    n_types = len(positive_items)
    main_name, main_area = positive_items[0]
    main_pct = (main_area / total) * 100.0

    if total <= 10 + EPS:
        bracket = "Do 10 ha"
        min_types = 2
        max_main = 75.0
        extra = None
    elif total <= 30 + EPS:
        bracket = "Od 10 do 30 ha"
        min_types = 3
        max_main = 60.0
        extra = ("Top2<=95%", 95.0, 2)
    else:
        bracket = "Više od 30 ha"
        min_types = 4
        max_main = 60.0
        extra = ("Top3<=90%", 90.0, 3)

    ok = True
    lines = []
    lines.append(f"Opći uvjet: {bracket}")
    lines.append(f"- Broj različitih kultura/uporaba: {n_types} (min {min_types})")
    if n_types < min_types:
        ok = False
        lines.append("  ✗ Ne zadovoljava minimalan broj kultura/uporaba.")
    else:
        lines.append("  ✓ OK")

    lines.append(f"- Glavna kultura/uporaba: '{main_name}' = {main_area:g} ha ({fmt_pct(main_pct)}) (limit {max_main:.0f}%)")
    if main_pct - max_main > 1e-9:
        ok = False
        lines.append("  ✗ Prelazi limit glavne kulture/uporabe.")
    else:
        lines.append("  ✓ OK")

    if extra:
        label, limit, k = extra
        topk_sum = sum(a for _, a in positive_items[:k])
        topk_pct = (topk_sum / total) * 100.0
        lines.append(f"- Zbroj {k} glavnih kultura: {topk_sum:g} ha ({fmt_pct(topk_pct)}) (limit {limit:.0f}%)")
        if topk_pct - limit > 1e-9:
            ok = False
            lines.append(f"  ✗ {label} nije zadovoljen.")
        else:
            lines.append(f"  ✓ {label} OK")

    return ok, "\n".join(lines)

def evaluate_natura_rule(total, items):
    natura_area = 0.0
    for n, a in items:
        if n.strip() == NATURA_LABEL:
            natura_area = a
            break

    natura_pct = (natura_area / total) * 100.0
    positive_items = [(n, a) for n, a in items if a > EPS]
    n_types = len(positive_items)

    ok = True
    lines = []
    lines.append("Poseban Natura 2000 uvjet:")
    lines.append(f"- Broj različitih kultura/uporaba: {n_types} (min 2)")
    if n_types < 2:
        ok = False
        lines.append("  ✗ Nema najmanje 2 različite kulture/uporabe.")
    else:
        lines.append("  ✓ OK")

    lines.append(f"- '{NATURA_LABEL}': {natura_area:g} ha ({fmt_pct(natura_pct)}) (limit 75%)")
    if natura_pct - 75.0 > 1e-9:
        ok = False
        lines.append("  ✗ Natura pašnjak prelazi 75%.")
    else:
        lines.append("  ✓ OK")

    return ok, "\n".join(lines)

st.set_page_config(page_title="Provjera raznolikosti", layout="centered")
st.title("Provjera raznolikosti kultura / uporabe zemljišta")

total = st.number_input("Ukupna površina (ha)", min_value=0.0, value=0.0, step=0.1, format="%.2f")
has_natura = st.checkbox("Imam pašnjak u Natura 2000 (poseban uvjet 75%)")

st.subheader("Kulture / uporabe")
if "rows" not in st.session_state:
    st.session_state.rows = [{"name": "Pšenica", "area": 0.0}]

# Natura row auto
if has_natura:
    if not any(r["name"] == NATURA_LABEL for r in st.session_state.rows):
        st.session_state.rows.append({"name": NATURA_LABEL, "area": 0.0})
else:
    st.session_state.rows = [r for r in st.session_state.rows if r["name"] != NATURA_LABEL]

for i, r in enumerate(st.session_state.rows):
    c1, c2, c3 = st.columns([6, 3, 2])
    r["name"] = c1.text_input("Naziv", value=r["name"], key=f"name_{i}")
    r["area"] = c2.number_input("ha", min_value=0.0, value=float(r["area"]), step=0.1, key=f"area_{i}")
    if c3.button("Ukloni", key=f"del_{i}") and (not has_natura or r["name"] != NATURA_LABEL):
        st.session_state.rows.pop(i)
        st.rerun()

st.button("Dodaj novu stavku", on_click=lambda: st.session_state.rows.append({"name": "", "area": 0.0}))

items = [(r["name"].strip(), float(r["area"])) for r in st.session_state.rows if r["name"].strip()]
sum_area = sum(a for _, a in items)
st.caption(f"Zbroj unesenih površina: {sum_area:.2f} ha")

if st.button("Provjeri uvjete"):
    if total <= 0:
        st.error("Ukupna površina mora biti > 0.")
    elif not items:
        st.error("Dodaj barem jednu kulturu/uporabu.")
    else:
        # tolerancija: 0.05 ha ili 0.5%
        if abs(sum_area - total) > max(0.05, total * 0.005):
            st.error(f"Zbroj ({sum_area:.2f}) se ne podudara s ukupnim ({total:.2f}). Ispravi unos.")
        else:
            ok_g, txt_g = evaluate_general_rule(total, items)
            st.text_area("Detalji (opći uvjet)", txt_g, height=180)

            ok_n = True
            if has_natura:
                ok_n, txt_n = evaluate_natura_rule(total, items)
                st.text_area("Detalji (Natura uvjet)", txt_n, height=160)

            if ok_g and ok_n:
                st.success("✅ ZAKLJUČAK: ZADOVOLJAVA UVJETE.")
            else:
                st.error("❌ ZAKLJUČAK: NE ZADOVOLJAVA UVJETE.")
