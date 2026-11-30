import csv
import io
from typing import Dict, List, Set

import pandas as pd
import streamlit as st

# ============================================================
# FOOD DELIVERY & E-WALLET MAPPING
# Prototype web app berbasis Python + Streamlit
# ============================================================

st.set_page_config(
    page_title="FOOD DELIVERY & E-WALLET MAPPING",
    page_icon="🧩",
    layout="wide",
    initial_sidebar_state="collapsed",

)

FOOD_OPTIONS = ["GoFood", "GrabFood", "ShopeeFood"]
WALLET_OPTIONS = ["GoPay", "DANA", "OVO", "ShopeePay"]

# Angka berikut adalah hasil agregat yang tercantum di jurnal.
# Jurnal tidak menyediakan identitas/pilihan setiap responden satu per satu.
JOURNAL_DATA = {
    "total": 22,
    "food_users": 18,
    "wallet_users": 17,
    "both": 17,
    "food_only": 1,
    "wallet_only": 0,
    "neither": 4,
    "app_counts": {
        "GoFood": 13,
        "ShopeeFood": 11,
        "DANA": 13,
        "GoPay": 10,
    },
}

# Data contoh sintetis hanya untuk mencoba fitur input, hapus,
# diagram, dan Combination Finder. Bukan data individu jurnal.
SAMPLE_RECORDS = [
    {"id": "M01", "food": ["GoFood"], "wallet": ["DANA"]},
    {"id": "M02", "food": ["GoFood", "GrabFood"], "wallet": ["GoPay"]},
    {"id": "M03", "food": ["ShopeeFood"], "wallet": ["DANA"]},
    {"id": "M04", "food": ["GoFood"], "wallet": []},
    {"id": "M05", "food": [], "wallet": ["OVO"]},
    {"id": "M06", "food": [], "wallet": []},
]

# -------------------------- Styling --------------------------
st.markdown(
    """
    <style>
      :root { --navy:#172554; --blue:#2563eb; --muted:#64748b; }
      .stApp { background: #f5f7fb; }
      .block-container { padding-top: 1.35rem; padding-bottom: 2.5rem; max-width: 1280px; }
      [data-testid="stHeader"] { background: rgba(245,247,251,0.92); }
      [data-testid="stToolbar"] { right: 1rem; }
      .hero {
        background: linear-gradient(125deg, #172554 0%, #1e40af 58%, #2563eb 100%);
        color: white; padding: 1.65rem 1.8rem; border-radius: 20px;
        box-shadow: 0 12px 28px rgba(30,64,175,.16); margin-bottom: 1rem;
      }
      .hero-kicker { color:#bfdbfe; font-size:.73rem; letter-spacing:.11em; font-weight:700; }
      .hero h1 { color:white; font-size:2.25rem; margin:.25rem 0 .15rem 0; line-height:1.12; }
      .hero p { color:#dbeafe; margin:.3rem 0 .75rem 0; max-width:780px; }
      .hero-chip {
        display:inline-block; border:1px solid rgba(219,234,254,.30); background:rgba(255,255,255,.10);
        color:#eff6ff; border-radius:999px; padding:.27rem .65rem; margin-right:.35rem;
        font-size:.72rem; font-weight:600;
      }
      .brand-row { display:flex; align-items:center; gap:12px; margin-bottom:1rem; }
      .brand-icon {
        width:46px; height:46px; display:flex; align-items:center; justify-content:center;
        background:#2563eb; color:white; border-radius:14px; font-size:1.5rem;
        box-shadow:0 6px 16px rgba(37,99,235,.20);
      }
      .brand-name { color:#172554; font-size:1rem; line-height:1.25; font-weight:800; letter-spacing:.012em; }
      .brand-sub { color:#64748b; font-size:.65rem; letter-spacing:.055em; }
      .section-title { color:#0f172a; font-size:1.35rem; font-weight:800; margin:.2rem 0 .1rem 0; }
      .section-sub { color:#64748b; font-size:.84rem; margin-bottom:1rem; }
      .metric-card {
        background:white; border:1px solid #e5eaf2; border-radius:16px; padding:1rem 1.05rem;
        min-height:112px; box-shadow:0 3px 12px rgba(15,23,42,.035);
      }
      .metric-label { color:#64748b; font-size:.77rem; font-weight:600; }
      .metric-value { color:#0f172a; font-size:2rem; font-weight:800; line-height:1.25; margin:.18rem 0; }
      .metric-note { color:#94a3b8; font-size:.72rem; }
      .panel {
        background:white; border:1px solid #e5eaf2; border-radius:16px; padding:1.1rem 1.2rem;
        box-shadow:0 3px 12px rgba(15,23,42,.025); margin-bottom:.7rem;
      }
      .panel-title { font-weight:800; color:#172554; margin-bottom:.5rem; }
      .small-muted { color:#64748b; font-size:.78rem; }
      .pill {
        display:inline-block; border-radius:999px; padding:.22rem .6rem; background:#eff6ff;
        color:#1d4ed8; font-size:.70rem; font-weight:700; margin-right:.25rem;
      }
      .venn-wrap { background:white; border:1px solid #e5eaf2; border-radius:16px; padding:.5rem; }
      .notice {
        border:1px solid #f5d58a; background:#fffbeb; color:#854d0e; padding:.75rem .9rem;
        border-radius:12px; font-size:.82rem; margin:.5rem 0 1rem 0;
      }
      div[data-testid="stRadio"] > div { gap:.35rem; }
      div[data-testid="stRadio"] label {
        background:white; border:1px solid #e2e8f0; padding:.42rem .8rem; border-radius:11px;
      }
      div[data-testid="stRadio"] label:has(input:checked) { border-color:#93c5fd; background:#eff6ff; }
      .stButton > button, .stDownloadButton > button {
        border-radius:11px; font-weight:700; min-height:2.6rem;
      }
      div[data-testid="stForm"] { background:#f8fafc; border:1px solid #e5eaf2; border-radius:15px; padding:1rem; }
      footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------- Session state ------------------------
if "records" not in st.session_state:
    st.session_state.records = [dict(r) for r in SAMPLE_RECORDS]
if "notice" not in st.session_state:
    st.session_state.notice = "Data awal merupakan data simulasi, bukan data individu dari jurnal."
if "menu" not in st.session_state:
    st.session_state.menu = "Dashboard"

# ---------------------- Core set logic ------------------------
def get_stats(records: List[Dict]) -> Dict:
    """Menghitung himpunan U, A, B dan seluruh operasi himpunan."""
    U: Set[str] = {r["id"] for r in records}
    A: Set[str] = {r["id"] for r in records if r["food"]}
    B: Set[str] = {r["id"] for r in records if r["wallet"]}
    return {
        "U": U,
        "A": A,
        "B": B,
        "union_set": A | B,
        "intersection_set": A & B,
        "a_only_set": A - B,
        "b_only_set": B - A,
        "neither_set": U - (A | B),
        "total": len(U),
        "a": len(A),
        "b": len(B),
        "union": len(A | B),
        "both": len(A & B),
        "a_only": len(A - B),
        "b_only": len(B - A),
        "neither": len(U - (A | B)),
    }


def percentage(value: int, total: int) -> str:
    return f"{(value / total * 100):.2f}%" if total else "0.00%"


def make_venn_svg(a_only: int, both: int, b_only: int, neither: int) -> str:
    """Diagram Venn sederhana yang menampilkan empat daerah himpunan."""
    return f"""
    <div class="venn-wrap">
      <svg viewBox="0 0 720 330" width="100%" role="img" aria-label="Diagram Venn operasi himpunan">
        <text x="248" y="42" text-anchor="middle" font-size="19" font-weight="700" fill="#1d4ed8">A</text>
        <text x="472" y="42" text-anchor="middle" font-size="19" font-weight="700" fill="#0f766e">B</text>
        <circle cx="290" cy="157" r="112" fill="#60a5fa" fill-opacity=".34" stroke="#2563eb" stroke-width="3"/>
        <circle cx="430" cy="157" r="112" fill="#5eead4" fill-opacity=".34" stroke="#0f766e" stroke-width="3"/>
        <text x="245" y="157" text-anchor="middle" font-size="28" font-weight="800" fill="#1e3a8a">{a_only}</text>
        <text x="360" y="157" text-anchor="middle" font-size="28" font-weight="800" fill="#0f172a">{both}</text>
        <text x="475" y="157" text-anchor="middle" font-size="28" font-weight="800" fill="#115e59">{b_only}</text>
        <text x="245" y="184" text-anchor="middle" font-size="12" fill="#1e40af">A saja</text>
        <text x="360" y="184" text-anchor="middle" font-size="12" fill="#334155">Irisan</text>
        <text x="475" y="184" text-anchor="middle" font-size="12" fill="#0f766e">B saja</text>
        <rect x="545" y="76" width="145" height="155" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>
        <text x="617" y="111" text-anchor="middle" font-size="12" fill="#64748b">Di luar A dan B</text>
        <text x="617" y="157" text-anchor="middle" font-size="30" font-weight="800" fill="#334155">{neither}</text>
        <text x="617" y="182" text-anchor="middle" font-size="12" fill="#64748b">Tidak keduanya</text>
        <text x="360" y="305" text-anchor="middle" font-size="12" fill="#64748b">Setiap angka menunjukkan jumlah responden pada masing-masing daerah.</text>
      </svg>
    </div>
    """


def records_to_csv(records: List[Dict]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Kode Responden", "Aplikasi Pesan Antar", "Dompet Digital"])
    for record in records:
        writer.writerow([record["id"], ", ".join(record["food"]), ", ".join(record["wallet"])])
    return buffer.getvalue()


def journal_report_text() -> str:
    d = JOURNAL_DATA
    return (
        "FOOD DELIVERY & E-WALLET MAPPING — RINGKASAN DATA JURNAL ASLI\n"
        "Pemetaan Pilihan Aplikasi Pesan Antar dan Dompet Digital Menggunakan Operasi Himpunan\n\n"
        f"Jumlah responden: {d['total']}\n"
        f"Pengguna aplikasi pesan antar (n(A)): {d['food_users']} ({percentage(d['food_users'], d['total'])})\n"
        f"Pengguna dompet digital (n(B)): {d['wallet_users']} ({percentage(d['wallet_users'], d['total'])})\n"
        f"Gabungan (n(A ∪ B)): {d['food_users'] + d['wallet_users'] - d['both']} ({percentage(d['food_users'] + d['wallet_users'] - d['both'], d['total'])})\n"
        f"Irisan (n(A ∩ B)): {d['both']} ({percentage(d['both'], d['total'])})\n"
        f"A − B: {d['food_only']} ({percentage(d['food_only'], d['total'])})\n"
        f"B − A: {d['wallet_only']} ({percentage(d['wallet_only'], d['total'])})\n"
        f"Komplemen A ∪ B: {d['neither']} ({percentage(d['neither'], d['total'])})\n\n"
        "Rincian aplikasi yang dilaporkan dalam jurnal:\n"
        "GoFood: 13; ShopeeFood: 11; DANA: 13; GoPay: 10.\n"
        "Catatan: angka merupakan data agregat jurnal. Identitas dan pilihan masing-masing responden tidak tersedia pada tabel agregat.\n"
    )


def simulation_report_text(records: List[Dict]) -> str:
    s = get_stats(records)
    return (
        "FOOD DELIVERY & E-WALLET MAPPING — LAPORAN DATA SIMULASI\n\n"
        f"Total responden: {s['total']}\n"
        f"Pengguna pesan antar: {s['a']}\n"
        f"Pengguna dompet digital: {s['b']}\n"
        f"Gabungan A ∪ B: {s['union']}\n"
        f"Irisan A ∩ B: {s['both']}\n"
        f"A − B (pesan antar saja): {s['a_only']}\n"
        f"B − A (dompet digital saja): {s['b_only']}\n"
        f"(A ∪ B)ᶜ (tidak keduanya): {s['neither']}\n\n"
        "Catatan: data ini merupakan data simulasi yang dapat diedit, bukan data individu dari jurnal.\n"
    )


# --------------------------- Header ---------------------------
st.markdown(
    """
    <div class="brand-row">
      <div class="brand-icon">🧩</div>
      <div>
        <div class="brand-name">FOOD DELIVERY &amp; E-WALLET MAPPING</div>
        <div class="brand-sub">SET THEORY BASED DIGITAL USAGE MAPPING</div>
      </div>
    </div>
    <div class="hero">
      <div class="hero-kicker">SMART DIGITAL USAGE MAPPING</div>
      <h1> Pemetaan Pilihan Aplikasi Pesan Antar dan Dompet Digital Menggunakan Operasi Himpunan.</h1>
      <span class="hero-chip">Set Theory</span>
      <span class="hero-chip">Data Mapping</span>
      <span class="hero-chip">Interactive Analysis</span>
    </div>
    """,
    unsafe_allow_html=True,
)

menu_options = ["Dashboard", "Data Responden", "Analisis Himpunan", "Combination Finder", "Laporan"]
selected_menu = st.radio(
    "Navigasi FOOD DELIVERY & E-WALLET MAPPING",
    menu_options,
    horizontal=True,
    label_visibility="collapsed",
    key="menu",
)
st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

# -------------------------- Dashboard -------------------------
if selected_menu == "Dashboard":
    st.markdown('<div class="section-title">Dashboard Overview</div>', unsafe_allow_html=True)
    
    st.markdown(
        '<div class="notice"><b>DATA JURNAL ASLI</b> · 22 responden. Data ini ditampilkan sebagai ringkasan agregat, bukan data individu. Data simulasi untuk mencoba fitur tersedia di menu Data Responden.</div>',
        unsafe_allow_html=True,
    )

    d = JOURNAL_DATA
    metric_cols = st.columns(4)
    metrics = [
        ("Total responden", d["total"], "Seluruh responden"),
        ("Pengguna pesan antar", d["food_users"], percentage(d["food_users"], d["total"])),
        ("Pengguna dompet digital", d["wallet_users"], percentage(d["wallet_users"], d["total"])),
        ("Menggunakan keduanya", d["both"], percentage(d["both"], d["total"])),
    ]
    for col, (label, value, note) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    left, right = st.columns([1.08, 1])
    with left:
        st.markdown('<div class="panel-title">Hasil Operasi Himpunan — Data Jurnal</div>', unsafe_allow_html=True)
        operation_rows = [
            ["A ∪ B", "Gabungan", 18, "81,82%"],
            ["A ∩ B", "Irisan", 17, "77,27%"],
            ["A − B", "Pesan antar saja", 1, "4,55%"],
            ["B − A", "Dompet digital saja", 0, "0,00%"],
            ["(A ∪ B)ᶜ", "Tidak menggunakan keduanya", 4, "18,18%"],
        ]
        st.dataframe(
            pd.DataFrame(operation_rows, columns=["Operasi", "Keterangan", "Jumlah", "Persentase"]),
            width="stretch",
            hide_index=True,
        )
    with right:
        st.markdown('<div class="panel-title">Aplikasi Paling Banyak Digunakan</div>', unsafe_allow_html=True)
        app_df = pd.DataFrame(
            {"Aplikasi": list(d["app_counts"].keys()), "Jumlah pengguna": list(d["app_counts"].values())}
        ).set_index("Aplikasi")
        st.bar_chart(app_df, height=265, width="stretch")
        st.caption("Rincian yang Tercantum pada Hasil Jurnal: GoFood = 13, ShopeeFood = 11, DANA = 13, dan GoPay = 10"
        ".")

# ----------------------- Data Responden -----------------------
elif selected_menu == "Data Responden":
    st.markdown('<div class="section-title">Data Responden</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Tambahkan atau hapus responden untuk mencoba sistem pemetaan.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="notice"><b>DATA SIMULASI</b> · Daftar di bawah merupakan contoh buatan untuk menguji prototype, bukan identitas maupun rekaman individu dari 22 responden jurnal.</div>',
        unsafe_allow_html=True,
    )

    with st.form("add_respondent_form", clear_on_submit=True):
        st.markdown("**Tambah responden baru**")
        code_col, food_col, wallet_col = st.columns([.8, 1.2, 1.2])
        with code_col:
            respondent_id = st.text_input("Kode responden", placeholder="Contoh: M07")
        with food_col:
            food_selection = st.multiselect("Aplikasi pesan antar", FOOD_OPTIONS, placeholder="Pilih aplikasi")
        with wallet_col:
            wallet_selection = st.multiselect("Dompet digital", WALLET_OPTIONS, placeholder="Pilih dompet digital")
        submitted = st.form_submit_button("＋ Tambahkan Responden", width="stretch", type="primary")

    if submitted:
        clean_id = respondent_id.strip().upper()
        current_ids = {r["id"] for r in st.session_state.records}
        if not clean_id:
            st.error("Masukkan kode responden terlebih dahulu.")
        elif clean_id in current_ids:
            st.error("Kode responden sudah digunakan. Gunakan kode yang berbeda.")
        else:
            st.session_state.records.append(
                {"id": clean_id, "food": list(food_selection), "wallet": list(wallet_selection)}
            )
            st.session_state.notice = "Responden berhasil ditambahkan ke data simulasi."
            st.success(st.session_state.notice)
            st.rerun()

    st.caption(st.session_state.notice)
    records = st.session_state.records
    st.markdown(f"**Daftar Responden Simulasi** · {len(records)} data")
    if records:
        view_rows = [
            {
                "Kode responden": r["id"],
                "Aplikasi pesan antar": ", ".join(r["food"]) if r["food"] else "Tidak ada",
                "Dompet digital": ", ".join(r["wallet"]) if r["wallet"] else "Tidak ada",
            }
            for r in records
        ]
        st.dataframe(pd.DataFrame(view_rows), width="stretch", hide_index=True)

        delete_col, reset_col = st.columns([1.5, 1])
        with delete_col:
            delete_id = st.selectbox("Pilih kode untuk dihapus", [r["id"] for r in records], key="delete_id")
            if st.button("🗑️ Hapus Responden Terpilih", width="stretch"):
                st.session_state.records = [r for r in st.session_state.records if r["id"] != delete_id]
                st.session_state.notice = f"Responden {delete_id} berhasil dihapus dari data simulasi."
                st.success(st.session_state.notice)
                st.rerun()
        with reset_col:
            st.write("")
            st.write("")
            if st.button("↻ Reset Data Simulasi", width="stretch"):
                st.session_state.records = [dict(r) for r in SAMPLE_RECORDS]
                st.session_state.notice = "Data simulasi dikembalikan ke data contoh awal."
                st.success(st.session_state.notice)
                st.rerun()

        st.download_button(
            "⬇️ Unduh Data Simulasi (CSV)",
            data=records_to_csv(records),
            file_name="food_delivery_e_wallet_mapping_data_simulasi.csv",
            mime="text/csv",
            width="stretch",
        )
    else:
        st.info("Belum ada responden. Tambahkan data melalui formulir di atas.")

# ---------------------- Analisis Himpunan ---------------------
elif selected_menu == "Analisis Himpunan":
    st.markdown('<div class="section-title">Set Operation Mapping</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Perhitungan otomatis untuk gabungan, irisan, selisih, dan komplemen.</div>', unsafe_allow_html=True)
    source = st.radio("Pilih sumber data", ["Data jurnal asli", "Data simulasi"], horizontal=True, key="analysis_source")

    if source == "Data jurnal asli":
        total = JOURNAL_DATA["total"]
        a = JOURNAL_DATA["food_users"]
        b = JOURNAL_DATA["wallet_users"]
        both = JOURNAL_DATA["both"]
        a_only = JOURNAL_DATA["food_only"]
        b_only = JOURNAL_DATA["wallet_only"]
        neither = JOURNAL_DATA["neither"]
        union = a + b - both
        source_note = "Angka agregat berasal dari hasil penelitian dalam jurnal."
    else:
        s = get_stats(st.session_state.records)
        total, a, b = s["total"], s["a"], s["b"]
        both, a_only, b_only, neither, union = s["both"], s["a_only"], s["b_only"], s["neither"], s["union"]
        source_note = "Angka dihitung dari data simulasi yang dapat diedit pada menu Data Responden."

    st.caption(source_note)
    metric_cols = st.columns(4)
    analysis_metrics = [
        ("Himpunan semesta (U)", total, "Total responden"),
        ("Gabungan (A ∪ B)", union, "Minimal satu layanan"),
        ("Irisan (A ∩ B)", both, "Menggunakan keduanya"),
        ("Komplemen (A ∪ B)ᶜ", neither, "Tidak menggunakan keduanya"),
    ]
    for col, (label, value, note) in zip(metric_cols, analysis_metrics):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    st.markdown('<div class="panel-title">Visualisasi Empat Daerah Himpunan</div>', unsafe_allow_html=True)
    st.markdown(make_venn_svg(a_only, both, b_only, neither), unsafe_allow_html=True)

    left, right = st.columns([1.1, 1])
    with left:
        st.markdown('<div class="panel-title">Hasil Set Operation</div>', unsafe_allow_html=True)
        rows = [
            ["A", "Pengguna pesan antar", a, percentage(a, total)],
            ["B", "Pengguna dompet digital", b, percentage(b, total)],
            ["A ∪ B", "Gabungan", union, percentage(union, total)],
            ["A ∩ B", "Irisan", both, percentage(both, total)],
            ["A − B", "Pesan antar saja", a_only, percentage(a_only, total)],
            ["B − A", "Dompet digital saja", b_only, percentage(b_only, total)],
            ["(A ∪ B)ᶜ", "Tidak keduanya", neither, percentage(neither, total)],
        ]
        st.dataframe(
            pd.DataFrame(rows, columns=["Operasi", "Keterangan", "Jumlah", "Persentase"]),
            width="stretch",
            hide_index=True,
        )
    with right:
        st.markdown('<div class="panel-title">Distribusi Empat Daerah</div>', unsafe_allow_html=True)
        distribution = pd.DataFrame(
            {"Kelompok": ["A saja", "A dan B", "B saja", "Di luar A dan B"], "Jumlah": [a_only, both, b_only, neither]}
        ).set_index("Kelompok")
        st.bar_chart(distribution, height=255, width="stretch")
        st.markdown('<div class="panel-title">Validasi Inklusi–Eksklusi</div>', unsafe_allow_html=True)
        st.latex(r"n(A\cup B)=n(A)+n(B)-n(A\cap B)")
        st.code(f"{union} = {a} + {b} - {both}")
        if union == a + b - both and a_only + both + b_only + neither == total:
            st.success("Validasi berhasil: hasil gabungan dan jumlah empat daerah sesuai.")
        else:
            st.error("Validasi tidak sesuai. Periksa kembali data yang dimasukkan.")

# ---------------------- Combination Finder -------------------
elif selected_menu == "Combination Finder":
    st.markdown('<div class="section-title">Combination Finder</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Cari responden berdasarkan kombinasi pilihan aplikasi pesan antar dan dompet digital.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="notice"><b>DATA SIMULASI</b> · Fitur pencarian membutuhkan data responden per individu. Karena jurnal hanya menyajikan hasil agregat, gunakan data contoh atau masukkan data sendiri pada menu Data Responden.</div>',
        unsafe_allow_html=True,
    )
    food_filter_col, wallet_filter_col = st.columns(2)
    with food_filter_col:
        food_filter = st.selectbox("Aplikasi pesan antar", ["Semua aplikasi"] + FOOD_OPTIONS)
    with wallet_filter_col:
        wallet_filter = st.selectbox("Dompet digital", ["Semua dompet digital"] + WALLET_OPTIONS)

    matches = []
    for record in st.session_state.records:
        food_ok = food_filter == "Semua aplikasi" or food_filter in record["food"]
        wallet_ok = wallet_filter == "Semua dompet digital" or wallet_filter in record["wallet"]
        if food_ok and wallet_ok:
            matches.append(record)

    st.markdown(f"<div class='metric-card'><div class='metric-label'>Hasil pencocokan</div><div class='metric-value'>{len(matches)}</div><div class='metric-note'>Responden cocok dengan filter yang dipilih</div></div>", unsafe_allow_html=True)
    st.write("")
    if matches:
        match_rows = [
            {
                "Kode responden": r["id"],
                "Aplikasi pesan antar": ", ".join(r["food"]) if r["food"] else "Tidak ada",
                "Dompet digital": ", ".join(r["wallet"]) if r["wallet"] else "Tidak ada",
                "Status": "Cocok",
            }
            for r in matches
        ]
        st.dataframe(pd.DataFrame(match_rows), width="stretch", hide_index=True)
    else:
        st.info("Belum ada responden yang cocok. Coba kombinasi aplikasi yang berbeda atau tambahkan data.")
    st.caption("Pencocokan menunjukkan bahwa responden menggunakan kedua jenis aplikasi yang dipilih. Ini bukan konfirmasi bahwa dompet digital tersebut diterima untuk membayar pesanan pada aplikasi pesan antar.")

# --------------------------- Laporan --------------------------
elif selected_menu == "Laporan":
    st.markdown('<div class="section-title">Report Center</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Tinjau dan unduh ringkasan hasil pemetaan.</div>', unsafe_allow_html=True)
    report_source = st.radio("Sumber laporan", ["Data jurnal asli", "Data simulasi"], horizontal=True, key="report_source")

    if report_source == "Data jurnal asli":
        report = journal_report_text()
        d = JOURNAL_DATA
        report_rows = [
            ["Total responden", d["total"], percentage(d["total"], d["total"])],
            ["Pengguna pesan antar", d["food_users"], percentage(d["food_users"], d["total"])],
            ["Pengguna dompet digital", d["wallet_users"], percentage(d["wallet_users"], d["total"])],
            ["Gabungan A ∪ B", d["food_users"] + d["wallet_users"] - d["both"], percentage(d["food_users"] + d["wallet_users"] - d["both"], d["total"])],
            ["Irisan A ∩ B", d["both"], percentage(d["both"], d["total"])],
            ["A − B", d["food_only"], percentage(d["food_only"], d["total"])],
            ["B − A", d["wallet_only"], percentage(d["wallet_only"], d["total"])],
            ["Tidak keduanya", d["neither"], percentage(d["neither"], d["total"])],
        ]
        csv_buffer = io.StringIO()
        writer = csv.writer(csv_buffer)
        writer.writerow(["Metrik", "Jumlah", "Persentase"])
        writer.writerows(report_rows)
        csv_data = csv_buffer.getvalue()
        csv_name = "food_delivery_e_wallet_mapping_ringkasan_jurnal.csv"
        text_name = "food_delivery_e_wallet_mapping_ringkasan_jurnal.txt"
    else:
        report = simulation_report_text(st.session_state.records)
        s = get_stats(st.session_state.records)
        report_rows = [
            ["Total responden", s["total"], percentage(s["total"], s["total"])],
            ["Pengguna pesan antar", s["a"], percentage(s["a"], s["total"])],
            ["Pengguna dompet digital", s["b"], percentage(s["b"], s["total"])],
            ["Gabungan A ∪ B", s["union"], percentage(s["union"], s["total"])],
            ["Irisan A ∩ B", s["both"], percentage(s["both"], s["total"])],
            ["A − B", s["a_only"], percentage(s["a_only"], s["total"])],
            ["B − A", s["b_only"], percentage(s["b_only"], s["total"])],
            ["Tidak keduanya", s["neither"], percentage(s["neither"], s["total"])],
        ]
        csv_data = records_to_csv(st.session_state.records)
        csv_name = "food_delivery_e_wallet_mapping_data_simulasi.csv"
        text_name = "food_delivery_e_wallet_mapping_laporan_simulasi.txt"

    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("**FOOD DELIVERY & E-WALLET MAPPING ANALYSIS REPORT**")
    st.dataframe(pd.DataFrame(report_rows, columns=["Metrik", "Jumlah", "Persentase"]), width="stretch", hide_index=True)
    st.download_button(
        "⬇️ Unduh Laporan (.txt)",
        data=report,
        file_name=text_name,
        mime="text/plain",
        width="stretch",
    )
    st.download_button(
        "⬇️ Unduh Data (.csv)",
        data=csv_data,
        file_name=csv_name,
        mime="text/csv",
        width="stretch",
    )
    st.markdown("</div>", unsafe_allow_html=True)
    if report_source == "Data jurnal asli":
        st.caption("Laporan ini merangkum angka agregat yang tercantum dalam jurnal. Jurnal tidak menyertakan daftar identitas atau pilihan individual seluruh responden.")
    else:
        st.caption("Laporan ini berasal dari data simulasi yang dapat diedit dan tidak boleh dilaporkan sebagai hasil penelitian asli.")

# --------------------------- Footer ---------------------------
st.markdown(
    """
    <hr style="border:none;border-top:1px solid #e2e8f0;margin-top:2rem;"/>
    <div style="display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;color:#94a3b8;font-size:.72rem;">
      <span><b style="color:#475569">FOOD DELIVERY &amp; E-WALLET MAPPING</b> · Set Theory Based Digital Usage Mapping</span>
    </div>
    """,
    unsafe_allow_html=True,
)
