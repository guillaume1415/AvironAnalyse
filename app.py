import os
import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ============================================================
#  Page config
# ============================================================
st.set_page_config(page_title="Analyse Aviron", layout="wide")

# ============================================================
#  Light-mode CSS
# ============================================================
LIGHT_CSS = """
<style>
/* ── backgrounds ──────────────────────────────────────────── */
.stApp,
.main .block-container,
[data-testid="stAppViewContainer"] {
    background-color: #eef2f7 !important;
}
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div:first-child {
    background-color: #d0dcea !important;
}
header[data-testid="stHeader"] {
    background-color: #eef2f7 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.12);
}

/* ── global text ──────────────────────────────────────────── */
.stApp, .stApp p, .stApp span, .stApp div,
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: #1c2e44 !important;
}

/* ── sidebar text ─────────────────────────────────────────── */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #1c2e44 !important;
}

/* ── tabs ─────────────────────────────────────────────────── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background-color: #d0dcea !important;
    border-radius: 6px 6px 0 0;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    color: #2c4a6a !important;
    background-color: transparent !important;
    font-weight: 500;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background-color: #b4ccdf !important;
    color: #0d1f35 !important;
    font-weight: 700;
}
[data-testid="stTabs"] [data-baseweb="tab-border"] {
    background-color: #2c5f8a !important;
}
[data-testid="stTabContent"] {
    background-color: #eef2f7 !important;
}

/* ── checkboxes & radio ───────────────────────────────────── */
[data-testid="stCheckbox"] label p,
[data-testid="stCheckbox"] span,
[data-testid="stRadio"] label p,
[data-testid="stRadio"] span,
[data-testid="stRadio"] div { color: #1c2e44 !important; }

[data-testid="stCheckbox"] input[type="checkbox"],
[data-testid="stRadio"] input[type="radio"] {
    accent-color: #2c5f8a !important;
}

/* ── toggle ───────────────────────────────────────────────── */
[data-testid="stToggle"] label p,
[data-testid="stToggle"] span { color: #1c2e44 !important; }

/* ── slider ───────────────────────────────────────────────── */
[data-testid="stSlider"] label p,
[data-testid="stSlider"] span { color: #1c2e44 !important; }

/* ── multiselect ──────────────────────────────────────────── */
[data-testid="stMultiSelect"] label p { color: #1c2e44 !important; }
[data-testid="stMultiSelect"] > div > div {
    background-color: #ffffff !important;
    border: 1px solid #8aaccc !important;
    border-radius: 6px;
}
[data-testid="stMultiSelect"] input,
[data-testid="stMultiSelect"] span { color: #1c2e44 !important; }
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background-color: #2c5f8a !important;
    color: #ffffff !important;
}

/* ── text input ───────────────────────────────────────────── */
[data-testid="stTextInput"] label p { color: #1c2e44 !important; }
[data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    color: #1c2e44 !important;
    border: 1px solid #8aaccc !important;
    border-radius: 6px;
}

/* ── caption / alert ──────────────────────────────────────── */
[data-testid="stCaptionContainer"] p { color: #3a5a7a !important; }
[data-testid="stAlert"] p { color: #1c2e44 !important; }
hr { border-color: #8aaccc !important; }
</style>
"""


def apply_light_mode() -> None:
    st.markdown(LIGHT_CSS, unsafe_allow_html=True)


# ============================================================
#  Plotly table (light-mode safe — bypasses Streamlit iframe)
# ============================================================

def plotly_table(ranking: pd.DataFrame, light: bool) -> None:
    """Render the nations ranking as a Plotly table (theme-aware)."""
    if light:
        h_fill, h_font = "#2c5f8a", "white"
        odd_fill, even_fill = "#f0f4f8", "#ffffff"
        cell_font_color = "#1c2e44"
        line_color = "#8aaccc"
    else:
        h_fill, h_font = "#1a4a70", "white"
        odd_fill, even_fill = "#1e2a3a", "#263445"
        cell_font_color = "#e8f0f8"
        line_color = "#3a5a7a"

    n = len(ranking)
    idx = list(range(1, n + 1))
    cols = list(ranking.columns)          # Pays, Or, Argent, Bronze, Total

    # Alternate row fill — one list per column
    row_fills = [odd_fill if i % 2 == 0 else even_fill for i in range(n)]
    col_fills = [row_fills for _ in range(len(cols) + 1)]

    col_widths = [40, 160, 60, 60, 60, 60]

    fig = go.Figure(go.Table(
        columnwidth=col_widths,
        header=dict(
            values=["#"] + cols,
            fill_color=h_fill,
            font=dict(color=h_font, size=13),
            align=["center", "left"] + ["center"] * (len(cols) - 1),
            height=36,
            line_color=line_color,
        ),
        cells=dict(
            values=[idx] + [ranking[c].tolist() for c in cols],
            fill_color=col_fills,
            font=dict(color=cell_font_color, size=12),
            align=["center", "left"] + ["center"] * (len(cols) - 1),
            height=28,
            line_color=line_color,
        ),
    ))
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=min(60 + n * 28, 660),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, use_container_width=True)


# ============================================================
#  DATA directory detection
# ============================================================

def find_data_dir() -> Path | None:
    base = Path(__file__).parent
    for c in [base / "DATA", base.parent / "DATA", Path.cwd() / "DATA"]:
        if c.is_dir():
            return c
    return None


# ============================================================
#  Constants
# ============================================================
OLYMPIC_YEARS = {2000, 2004, 2008, 2012, 2016, 2020, 2021, 2024}

COMP_TYPE_MAP: dict[str, str] = {
    "Olympic Games":                          "JO",
    "World Rowing Championships":             "WCH",
    "European Rowing Championships":          "ECH",
    "World Rowing U23 Championships":         "U23WCH",
    "World Rowing  U23 Championships":        "U23WCH",
    "World Rowing Under 19 Championships":    "JWCH",
    "European Rowing Under 23 Championships": "EU23CH",
    "World Rowing Cup II":                    "WCup",
    "World Rowing Cup III":                   "WCup",
    "World Rowing Cup IV F":                  "WCup",
    "World Rowing Cup":                       "WCup",
}

_DIR_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"^U23WCH",          re.I), "U23WCH"),
    (re.compile(r"^JWCH",            re.I), "JWCH"),
    (re.compile(r"^ERU23CH",         re.I), "EU23CH"),
    (re.compile(r"^WCH",             re.I), "WCH"),
    (re.compile(r"^OG",              re.I), "JO"),
    (re.compile(r"^(ECH|EC\d|ECM)",  re.I), "ECH"),
    (re.compile(r"^WCP",             re.I), "WCup"),
]


def parse_dir_name(dir_name: str) -> tuple[str, int | None]:
    m = re.search(r"(\d{4})", dir_name)
    year = int(m.group(1)) if m else None
    for pattern, ctype in _DIR_PATTERNS:
        if pattern.match(dir_name):
            return ctype, year
    return "Other", year


def comp_label(comp_code: str) -> str:
    """Human-readable label for a CompetitionCode.

    WCp2_2024_1  →  WCp2 2024/1
    WCH_2022_1   →  WCH 2022
    OG_2024      →  JO 2024
    ECH_2023_1   →  ECH 2023
    """
    replacements = {"OG": "JO", "WCp2": "WCp2", "WCp3": "WCp3",
                    "WCp3F": "WCp3F", "WCp4F": "WCp4F"}
    m = re.match(r"([A-Za-z0-9]+)_(\d{4})(?:_(\d+))?", comp_code)
    if not m:
        return comp_code
    prefix, year, rnd = m.group(1), m.group(2), m.group(3)
    label_prefix = replacements.get(prefix, prefix)
    if rnd and rnd != "1":
        return f"{label_prefix} {year}/R{rnd}"
    return f"{label_prefix} {year}"


COMP_UI: list[tuple[str, str, bool]] = [
    ("WCH",  "Championnats du monde",  True),
    ("ECH",  "Championnats d'Europe",  False),
    ("JO",   "Jeux Olympiques",        True),
    ("WCup", "Coupe du monde",         False),
]

# When the user ticks a high-level championship, this map expands it to the
# actual `comp_type` codes that should be included, depending on which age
# categories are selected.
def expand_comp_types(ui_keys: list[str], age_cats: list[str]) -> list[str]:
    """Translate the 4 UI championship keys + age categories into actual comp_type codes."""
    out: set[str] = set()
    want_u23    = "U23"    in age_cats
    want_junior = "Junior" in age_cats
    for k in ui_keys:
        if k == "WCH":
            out.add("WCH")
            if want_u23:    out.add("U23WCH")
            if want_junior: out.add("JWCH")
        elif k == "ECH":
            out.add("ECH")
            if want_u23:    out.add("EU23CH")
        elif k == "JO":
            out.add("JO")
        elif k == "WCup":
            out.add("WCup")
    return sorted(out)

METRIC_DASH: dict[str, str] = {
    "Engages":    "dash",
    "Finalistes": "dot",
    "Medailles":  "dashdot",
    "Champions":  "solid",
}
METRIC_LABEL: dict[str, str] = {
    "Engages":    "Engagés",
    "Finalistes": "Finalistes",
    "Medailles":  "Médaillés",
    "Champions":  "Champions",
}

COLORS = [
    "#e41a1c", "#377eb8", "#4daf4a", "#984ea3",
    "#ff7f00", "#a65628", "#f781bf", "#555555",
    "#66c2a5", "#fc8d62",
]

# ============================================================
#  Row-level classifiers
# ============================================================

_PARA_PREFIXES = ("PR", "ASM", "ASW", "TAM", "TAW", "TAMix", "LTAMix", "IDMix")


def classify_age(cc: str) -> str:
    for p in _PARA_PREFIXES:
        if cc.startswith(p):
            return "Para"
    if cc.startswith("J"):
        return "Junior"
    if cc.startswith("B"):
        return "U23"
    return "Senior"


def flag_lw(cc: str) -> bool:
    return bool(re.match(r"^(BL[MW]|L[MW])", cc))


def flag_mix(cc: str) -> bool:
    return "Mix" in cc or "mix" in cc


def gender_of(cc: str) -> str:
    if "Mix" in cc or "mix" in cc:
        return "Mixed"
    m = re.search(r"[MW](?=[\d\-\+])", cc)
    if m:
        return "Men" if m.group() == "M" else "Women"
    return "Unknown"


def flag_final_a(cat: str) -> bool:
    """True if the race code denotes 'Final A' (the medal race).

    Covers three eras of World Rowing file formats:
      - 'FA'            → modern short code
      - 'F'             → older WCH (2010–2013) when a single Final exists
      - '… Final A'     → 2022+ verbose format
    """
    s = cat.strip().upper()
    if s in ("FA", "F"):
        return True
    return s.endswith(" FINAL A")


# ============================================================
#  Data loading
# ============================================================

@st.cache_data(show_spinner="Chargement des données…")
def load_data(data_dir: str) -> pd.DataFrame:
    dfs: list[pd.DataFrame] = []

    for root, _, files in os.walk(data_dir):
        if "results.csv" not in files:
            continue
        path = Path(root) / "results.csv"
        try:
            tmp = pd.read_csv(path, low_memory=False, dtype=str)
        except Exception:
            continue

        dir_name = Path(root).name
        dir_type, dir_year = parse_dir_name(dir_name)

        for col in ("competitionTypeDisplayName", "CompetitionCode", "competitionYear", "date", "boatId"):
            if col not in tmp.columns:
                tmp[col] = ""

        # Use directory name as CompetitionCode when the column is empty/missing
        empty_code = tmp["CompetitionCode"].fillna("").str.strip() == ""
        tmp.loc[empty_code, "CompetitionCode"] = dir_name

        tmp["_dir_type"] = dir_type
        tmp["_dir_year"] = str(dir_year) if dir_year else ""
        dfs.append(tmp)

    if not dfs:
        return pd.DataFrame()

    df = pd.concat(dfs, ignore_index=True).drop_duplicates()

    for col in ("categorie", "categorieclass", "DisplayName",
                "competitionTypeDisplayName", "CompetitionCode", "date"):
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Country codes: uppercase. World Rowing appends a digit suffix when a
    # nation enters several boats in the same event (e.g. FRA1, FRA2, NZL2).
    # Strip the suffix so both boats roll up under the canonical IOC code —
    # boatId already keeps them distinguishable downstream.
    df["DisplayName"] = df["DisplayName"].str.upper()
    df["DisplayName"] = df["DisplayName"].str.replace(
        r"^([A-Z]{3})\d+$", r"\1", regex=True,
    )
    df = df[df["DisplayName"].str.fullmatch(r"[A-Z]{3}", na=False)].copy()

    df["Rank"] = pd.to_numeric(df["Rank"], errors="coerce")

    yr_col = pd.to_numeric(df["competitionYear"], errors="coerce")
    yr_dir = pd.to_numeric(df["_dir_year"], errors="coerce")
    df["competitionYear"] = yr_col.fillna(yr_dir).astype("Int64")

    df["comp_type"] = df["competitionTypeDisplayName"].map(COMP_TYPE_MAP).fillna("Other")
    other_mask = df["comp_type"] == "Other"
    df.loc[other_mask, "comp_type"] = df.loc[other_mask, "_dir_type"]

    # Parse competition date; fall back to Jan-1 of year if missing
    df["comp_date"] = pd.to_datetime(df["date"], errors="coerce")
    fallback_year = df["competitionYear"].astype("object").where(df["comp_date"].isna())
    df["comp_date"] = df["comp_date"].fillna(
        pd.to_datetime(fallback_year.dropna().astype(str) + "-01-01", errors="coerce")
    )
    # One canonical date per CompetitionCode (earliest race date)
    min_dates = df.groupby("CompetitionCode")["comp_date"].transform("min")
    df["comp_date"] = min_dates

    df["age_cat"]         = df["categorieclass"].apply(classify_age)
    df["is_lw"]           = df["categorieclass"].apply(flag_lw)
    df["is_mix"]          = df["categorieclass"].apply(flag_mix)
    df["gender"]          = df["categorieclass"].apply(gender_of)
    df["is_fa"]           = df["categorie"].apply(flag_final_a)
    df["is_olympic_year"] = df["competitionYear"].isin(OLYMPIC_YEARS)
    df["comp_label"]      = df["CompetitionCode"].apply(comp_label)

    return df


# ============================================================
#  Tab 1 – Suivi longitudinal
# ============================================================

def compute_longitudinal(
    df: pd.DataFrame,
    countries: list[str],
    year_range: tuple[int, int],
    comp_types: list[str],
    age_cats: list[str],
    excl_lw: bool,
    excl_wch_olympic: bool,
) -> pd.DataFrame:

    mask = (
        df["DisplayName"].isin(countries)
        & (df["competitionYear"] >= year_range[0])
        & (df["competitionYear"] <= year_range[1])
        & df["comp_type"].isin(comp_types)
    )
    if excl_lw:
        mask &= ~df["is_lw"]
    if excl_wch_olympic:
        mask &= ~(df["is_olympic_year"] & (df["comp_type"] == "WCH"))
    if age_cats:
        mask &= df["age_cat"].isin(age_cats)

    filt = df[mask]
    rows: list[dict] = []

    has_boatid = "boatId" in filt.columns

    def boat_keys(sub: pd.DataFrame) -> list[tuple[str, str]]:
        """Return one (categorieclass, boatId) per distinct boat present in `sub`."""
        if sub.empty:
            return []
        if has_boatid:
            tmp = sub[["categorieclass", "boatId"]].copy()
            tmp["boatId"] = tmp["boatId"].fillna("").astype(str)
            # When boatId is missing fall back to the class itself
            tmp.loc[tmp["boatId"] == "", "boatId"] = tmp["categorieclass"]
        else:
            tmp = sub[["categorieclass"]].copy()
            tmp["boatId"] = tmp["categorieclass"]
        return list(tmp.drop_duplicates().itertuples(index=False, name=None))

    def label_boats(boats: list[tuple[str, str]]) -> str:
        """Build a display string, appending '(n)' when several boats share a class."""
        if not boats:
            return "—"
        classes = [c for c, _ in boats]
        counts: dict[str, int] = {}
        for c in classes:
            counts[c] = counts.get(c, 0) + 1
        seen: dict[str, int] = {}
        out: list[str] = []
        for c, _b in sorted(boats, key=lambda x: x[0]):
            if counts[c] > 1:
                seen[c] = seen.get(c, 0) + 1
                out.append(f"{c} ({seen[c]})")
            else:
                out.append(c)
        return ", ".join(out)

    for country in countries:
        cdf = filt[filt["DisplayName"] == country]

        # Group by individual competition (not just year)
        for comp_code, cdf_comp in cdf.groupby("CompetitionCode"):
            first = cdf_comp.iloc[0]
            year       = int(first["competitionYear"]) if pd.notna(first["competitionYear"]) else 0
            comp_dt    = first["comp_date"]
            lbl        = first["comp_label"]
            ctype      = first["comp_type"]

            fa = cdf_comp[cdf_comp["is_fa"]]

            eng_boats = boat_keys(cdf_comp)
            fin_boats = boat_keys(fa)
            med_boats = boat_keys(fa[fa["Rank"] <= 3])
            cha_boats = boat_keys(fa[fa["Rank"] == 1])

            rows.append({
                "country":    country,
                "year":       year,
                "comp_code":  comp_code,
                "comp_label": lbl,
                "comp_type":  ctype,
                "comp_date":  comp_dt,
                "Engages":    len(eng_boats), "Engages_d":    label_boats(eng_boats),
                "Finalistes": len(fin_boats), "Finalistes_d": label_boats(fin_boats),
                "Medailles":  len(med_boats), "Medailles_d":  label_boats(med_boats),
                "Champions":  len(cha_boats), "Champions_d":  label_boats(cha_boats),
            })

    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values(["country", "comp_date"])


def render_longitudinal(df: pd.DataFrame, light: bool) -> None:
    col_ctrl, col_chart = st.columns([1, 3])

    with col_ctrl:
        all_countries = sorted(df["DisplayName"].unique())
        countries = st.multiselect(
            "Pays", all_countries,
            default=["FRA"] if "FRA" in all_countries else all_countries[:1],
            key="lng_countries",
        )

        st.markdown("**Afficher**")
        c1, c2 = st.columns(2)
        metrics: list[str] = []
        for key, col in [("Engages", c1), ("Finalistes", c2),
                          ("Medailles", c1), ("Champions", c2)]:
            if col.checkbox(METRIC_LABEL[key], value=True, key=f"lng_m_{key}"):
                metrics.append(key)

        st.markdown("**Championnats**")
        c1, c2 = st.columns(2)
        ui_comp_keys: list[str] = []
        for i, (k, lbl, default) in enumerate(COMP_UI):
            if [c1, c2][i % 2].checkbox(lbl, value=default, key=f"lng_ct_{k}"):
                ui_comp_keys.append(k)

        st.markdown("**Catégorie**")
        c1, c2 = st.columns(2)
        age_map = [
            ("Senior", "Élite",  c1, True),
            ("U23",    "U23",    c2, False),
            ("Junior", "Junior", c1, False),
            ("Para",   "Para",   c2, False),
        ]
        age_cats: list[str] = []
        for key, lbl, col, default in age_map:
            if col.checkbox(lbl, value=default, key=f"lng_a_{key}"):
                age_cats.append(key)

        # No category selected → default to Élite
        if not age_cats:
            age_cats = ["Senior"]

        # Expand the 4 UI championships into actual comp_type codes based on the
        # selected age categories (U23 → +U23WCH/+EU23CH, Junior → +JWCH).
        comp_types = expand_comp_types(ui_comp_keys, age_cats)

        excl_lw = st.checkbox(
            "Ne pas prendre en compte les poids légers",
            value=True, key="lng_excl_lw",
        )
        excl_wch_olympic = st.checkbox(
            "Ne pas prendre en compte les WCH les années olympiques",
            value=True, key="lng_excl_og",
        )

    year_min = int(df["competitionYear"].min())
    year_max = int(df["competitionYear"].max())
    year_range: tuple[int, int] = st.slider(
        "Plage d'années", year_min, year_max, (1990, year_max), step=1, key="lng_yr",
    )
    st.markdown("---")

    if not countries or not metrics or not comp_types:
        with col_chart:
            st.info("Sélectionnez un pays, une métrique et un type de compétition.")
        return

    data = compute_longitudinal(
        df, countries, year_range, comp_types,
        age_cats,
        excl_lw, excl_wch_olympic,
    )

    with col_chart:
        if data.empty:
            st.warning("Aucune donnée pour cette sélection.")
            return

        plot_tpl = "plotly_white" if light else "plotly_dark"
        fig = go.Figure()

        for ci, country in enumerate(countries):
            color = COLORS[ci % len(COLORS)]
            cdf = data[data["country"] == country].sort_values("comp_date")

            for metric in metrics:
                lbl = METRIC_LABEL[metric]
                # customdata: [detail_str, comp_label]
                custom = cdf[[f"{metric}_d", "comp_label"]].values

                fig.add_trace(go.Scatter(
                    x=cdf["comp_date"],
                    y=cdf[metric],
                    mode="lines+markers",
                    name=f"({country},{lbl})",
                    line=dict(color=color, dash=METRIC_DASH[metric], width=2),
                    marker=dict(color=color, size=7),
                    customdata=custom,
                    hovertemplate=(
                        f"<b>{country} – {lbl}</b><br>"
                        "Compétition : <b>%{customdata[1]}</b><br>"
                        "Nombre : <b>%{y}</b><br>"
                        "Embarcations : %{customdata[0]}"
                        "<extra></extra>"
                    ),
                ))

        # X-axis: year ticks on a datetime axis
        x0 = f"{year_range[0]}-01-01"
        x1 = f"{year_range[1]}-12-31"
        fig.update_layout(
            template=plot_tpl,
            xaxis=dict(
                range=[x0, x1],
                tickformat="%Y",
                dtick="M12",
                tickangle=-45,
                title="",
            ),
            yaxis=dict(title="Nombre d'embarcations", rangemode="tozero"),
            hovermode="closest",
            legend=dict(orientation="h", yanchor="top", y=-0.2, x=0),
            margin=dict(b=110, t=20),
            height=520,
        )
        st.plotly_chart(fig, use_container_width=True)


# ============================================================
#  Tab 2 – Classement des nations
# ============================================================

def compute_rankings(
    df: pd.DataFrame,
    year_range: tuple[int, int],
    comp_types: list[str],
    age_cats: list[str],
    gender: str,
    excl_lw: bool,
    excl_mix: bool,
) -> pd.DataFrame:

    mask = (
        (df["competitionYear"] >= year_range[0])
        & (df["competitionYear"] <= year_range[1])
        & df["comp_type"].isin(comp_types)
        & df["age_cat"].isin(age_cats)
        & df["is_fa"]
        & (df["Rank"] <= 3)
    )
    if excl_lw:
        mask &= ~df["is_lw"]
    if excl_mix:
        mask &= ~df["is_mix"]
    if gender != "Total":
        mask &= df["gender"] == gender

    filt = df[mask]
    if filt.empty:
        return pd.DataFrame()

    rows: list[dict] = []
    for country, grp in filt.groupby("DisplayName"):
        gold   = int((grp["Rank"] == 1).sum())
        silver = int((grp["Rank"] == 2).sum())
        bronze = int((grp["Rank"] == 3).sum())
        rows.append({
            "Pays":   country,
            "Or":     gold,
            "Argent": silver,
            "Bronze": bronze,
            "Total":  gold + silver + bronze,
        })

    result = (
        pd.DataFrame(rows)
        .sort_values(["Or", "Argent", "Bronze", "Total"], ascending=False)
        .reset_index(drop=True)
    )
    result.index = range(1, len(result) + 1)
    return result


def render_classement(df: pd.DataFrame, light: bool) -> None:
    col_ctrl, col_table = st.columns([1, 3])

    with col_ctrl:
        st.markdown("**Championnats**")
        c1, c2 = st.columns(2)
        ui_comp_keys: list[str] = []
        for i, (k, lbl, default) in enumerate(COMP_UI):
            if [c1, c2][i % 2].checkbox(lbl, value=default, key=f"cl_ct_{k}"):
                ui_comp_keys.append(k)

        st.markdown("**Catégorie**")
        c1, c2 = st.columns(2)
        cl_age_map = [
            ("Senior", "Élite",  c1, True),
            ("U23",    "U23",    c2, False),
            ("Junior", "Junior", c1, False),
            ("Para",   "Para",   c2, False),
        ]
        age_cats: list[str] = []
        for key, lbl, col, default in cl_age_map:
            if col.checkbox(lbl, value=default, key=f"cl_a_{key}"):
                age_cats.append(key)
        if not age_cats:
            age_cats = ["Senior"]

        comp_types = expand_comp_types(ui_comp_keys, age_cats)

        gender = st.radio(
            "Genre", ["Total", "Men", "Women", "Mixed"],
            horizontal=True, key="cl_gender",
        )
        excl_lw  = st.checkbox("Exclure les poids légers (PL)", value=True,  key="cl_excl_lw")
        excl_mix = st.checkbox("Exclure les Mixed events",       value=False, key="cl_excl_mix")

    year_min = int(df["competitionYear"].min())
    year_max = int(df["competitionYear"].max())
    year_range: tuple[int, int] = st.slider(
        "Plage d'années", year_min, year_max, (year_min, year_max), step=1, key="cl_yr",
    )
    st.markdown("---")

    if not comp_types:
        with col_table:
            st.info("Sélectionnez au moins un type de compétition.")
        return

    ranking = compute_rankings(df, year_range, comp_types, age_cats, gender, excl_lw, excl_mix)

    with col_table:
        if ranking.empty:
            st.warning("Aucune donnée pour cette sélection.")
        else:
            # Native dataframe → columns are sortable by clicking the header
            st.dataframe(
                ranking,
                use_container_width=True,
                height=min(60 + len(ranking) * 35, 660),
                column_config={
                    "Pays":   st.column_config.TextColumn("Pays", width="medium"),
                    "Or":     st.column_config.NumberColumn("Or",     format="%d"),
                    "Argent": st.column_config.NumberColumn("Argent", format="%d"),
                    "Bronze": st.column_config.NumberColumn("Bronze", format="%d"),
                    "Total":  st.column_config.NumberColumn("Total",  format="%d"),
                },
            )
            st.caption(
                f"{len(ranking)} nations · cliquez sur l'en-tête d'une colonne pour trier · "
                f"{'PL exclus' if excl_lw else 'PL inclus'} · "
                f"{'Mixed exclus' if excl_mix else 'Mixed inclus'}"
            )


# ============================================================
#  Main
# ============================================================

def main() -> None:
    with st.sidebar:
        st.markdown("### Paramètres")
        light = st.toggle("Mode clair", value=False, key="light_mode")
        st.markdown("---")
        st.markdown(
            "Sources : World Rowing  \n"
            "WCH · ECH · JO · World Cup · U23 · Junior  \n"
            "Données : dossier `DATA/`"
        )

    if light:
        apply_light_mode()

    st.title("Analyse de la performance en aviron")

    data_dir = find_data_dir()
    if data_dir is None:
        st.warning("Dossier `DATA` introuvable automatiquement.")
        raw = st.text_input(
            "Chemin complet vers le dossier DATA",
            placeholder="/chemin/vers/DATA",
        )
        if not raw or not Path(raw).is_dir():
            st.info("En attente du chemin vers les données…")
            return
        data_dir = Path(raw)

    df = load_data(str(data_dir))
    if df.empty:
        st.error(f"Aucune donnée trouvée dans `{data_dir}`.")
        return

    tab1, tab2 = st.tabs(["Suivi longitudinal", "Classement des nations"])
    with tab1:
        render_longitudinal(df, light)
    with tab2:
        render_classement(df, light)


if __name__ == "__main__":
    main()
