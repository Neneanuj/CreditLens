"""Design system for the Credit Risk Workbench.

Colour values come from the validated reference palette. The three categorical
slots used here (blue / orange / aqua) were checked with the palette validator
on the light surface under `--pairs all`:

    Lightness band      PASS   all inside L 0.43-0.78
    Chroma floor        PASS   all >= 0.1
    CVD separation      PASS   worst all-pairs dE 12.6 (deutan)
    Normal-vision floor PASS   worst all-pairs dE 23.0
    Contrast vs surface WARN   orange 2.88, aqua 2.54 -> relief required

The contrast WARN is discharged the way the method requires: every chart that
uses orange or aqua ships visible labels and a table of the same numbers, so
colour never carries meaning on its own.
"""

from __future__ import annotations

# --- Categorical slots (fixed order, never cycled) -------------------------
SERIES_1 = "#257de0"   # blue
SERIES_2 = "#f47230"   # orange
SERIES_3 = "#00b894"   # aqua
CATEGORICAL = [SERIES_1, SERIES_2, SERIES_3]

# --- Status (reserved; always shipped with an icon or label) ---------------
GOOD = "#0aac23"
WARNING = "#fbb315"
CRITICAL = "#dc3c3d"
SUCCESS_TEXT = "#006c10"

# --- Surfaces and ink ------------------------------------------------------
SURFACE = "#ffffff"        # chart surface / card
PAGE = "#f7f8fa"           # page plane
INK = "#191919"            # primary text
INK_2 = "#666666"          # secondary text (axis, legend, subtitle)
INK_3 = "#8b8b8b"          # tertiary
GRID = "#e7e7e7"           # hairline gridline
AXIS = "#c2c2c2"           # baseline
BORDER = "rgba(11,11,11,0.10)"
NEUTRAL_MARK = "#d4d8dd"   # de-emphasised marks (rejected / context)

FONT = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'


# ---------------------------------------------------------------------------
# Plotly template
# ---------------------------------------------------------------------------

def plotly_layout(height: int = 360, **overrides) -> dict:
    """Shared layout: recessive chrome, generous margins, consistent type."""
    layout = dict(
        height=height,
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        font=dict(family=FONT, size=12, color=INK_2),
        title_text="",
        margin=dict(l=8, r=8, t=8, b=8),
        xaxis=dict(
            gridcolor=GRID, zerolinecolor=AXIS, linecolor=AXIS,
            tickfont=dict(size=11, color=INK_2),
            title_font=dict(size=11, color=INK_2),
        ),
        yaxis=dict(
            gridcolor=GRID, zerolinecolor=AXIS, linecolor=AXIS,
            tickfont=dict(size=11, color=INK_2),
            title_font=dict(size=11, color=INK_2),
        ),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
            font=dict(size=11, color=INK_2),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=SURFACE, bordercolor=BORDER,
            font=dict(family=FONT, size=12, color=INK),
        ),
        bargap=0.28,
    )
    layout.update(overrides)
    return layout


# ---------------------------------------------------------------------------
# Page CSS
# ---------------------------------------------------------------------------

CSS = f"""
<style>
  @media (prefers-reduced-motion: no-preference) {{
    .cr-fade {{ animation: crFade .35s ease both; }}
    @keyframes crFade {{ from {{opacity:0; transform:translateY(4px);}} to {{opacity:1; transform:none;}} }}
  }}

  .stApp {{ background: {PAGE}; }}

  /* Hide Streamlit chrome: toolbar ("Deploy"), menu, the coloured top
     decoration and the keyboard-shortcut hint that bleeds into the header. */
  #MainMenu, footer,
  [data-testid="stToolbar"], [data-testid="stDecoration"],
  [data-testid="stStatusWidget"], [data-testid="stToolbarActions"] {{
    display: none !important;
  }}
  [data-testid="stHeader"] {{ background: transparent; height: 0; }}

  .block-container {{
    padding-top: 3.4rem; padding-bottom: 4rem;
    max-width: 1320px;
  }}

  /* The broad font rule above also matches Streamlit's icon spans (their class
     starts with "st-"), which replaced the Material ligature font and rendered
     icon names as literal text. Restore the icon font explicitly. */
  [data-testid="stIconMaterial"],
  span.material-symbols-rounded,
  .material-icons, .material-icons-outlined {{
    font-family: "Material Symbols Rounded", "Material Icons" !important;
  }}

  /* Equal-height cards: a real grid, rather than trying to make Streamlit's
     column children stretch (which they do not do reliably). */
  .cr-grid {{ display: grid; gap: 1rem; align-items: stretch; }}
  .cr-grid-3 {{ grid-template-columns: repeat(3, 1fr); }}
  .cr-grid-2 {{ grid-template-columns: repeat(2, 1fr); }}
  @media (max-width: 1100px) {{
    .cr-grid-3, .cr-grid-2 {{ grid-template-columns: 1fr; }}
  }}

  html, body, [class*="st-"]:not([data-testid="stIconMaterial"]) {{ font-family: {FONT}; }}

  h1, h2, h3, h4 {{ color: {INK}; letter-spacing: -0.021em; font-weight: 640; }}
  h1 {{ font-size: 1.95rem; line-height: 1.15; }}
  h2 {{ font-size: 1.28rem; margin-top: .2rem; }}
  h3 {{ font-size: 1.04rem; }}
  p, li {{ color: #3d3d3d; font-size: 0.935rem; line-height: 1.62; }}

  /* ---- page header ---- */
  .cr-head {{ margin-bottom: 1.5rem; }}
  .cr-eyebrow {{
    font-size: .70rem; font-weight: 700; letter-spacing: .13em;
    text-transform: uppercase; color: {SERIES_1}; margin-bottom: .42rem;
  }}
  .cr-sub {{ color: {INK_2}; font-size: .97rem; max-width: 70ch; margin-top: .4rem; line-height:1.6; }}
  .cr-rule {{ height: 3px; width: 54px; border-radius: 2px;
              background: linear-gradient(90deg, {SERIES_1}, {SERIES_3}); margin: .95rem 0 0; }}

  /* ---- section label ---- */
  .cr-section {{
    font-size: .70rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase;
    color: {INK_3}; margin: 2.1rem 0 .55rem; display:flex; align-items:center; gap:.6rem;
  }}
  .cr-section::after {{ content:""; flex:1; height:1px; background:{GRID}; }}

  /* ---- stat tiles ---- */
  .cr-tile {{
    background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px;
    padding: 1.0rem 1.15rem; height: 100%;
    box-shadow: 0 1px 2px rgba(16,24,40,.04);
  }}
  .cr-tile-label {{
    font-size: .74rem; font-weight: 600; letter-spacing: .04em;
    text-transform: uppercase; color: {INK_3}; margin-bottom: .40rem;
  }}
  /* Greek letters must not be case-mapped - uppercase alpha reads as Latin "A". */
  .cr-tile-label .keep-case {{ text-transform: none; }}
  .cr-tile-value {{ font-size: 1.92rem; font-weight: 660; color: {INK}; line-height: 1.05; }}
  .cr-tile-note {{ font-size: .80rem; color: {INK_2}; margin-top: .34rem; }}
  .cr-accent {{ border-left: 3px solid {SERIES_1}; }}

  /* ---- generic card ---- */
  .cr-card {{
    background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 12px;
    padding: 1.15rem 1.3rem; box-shadow: 0 1px 2px rgba(16,24,40,.04);
  }}
  .cr-card h4 {{ margin: 0 0 .5rem; font-size: .98rem; }}
  .cr-card p:last-child {{ margin-bottom: 0; }}

  /* ---- chips ---- */
  .cr-chip {{
    display:inline-block; padding: .18rem .56rem; border-radius: 999px;
    font-size: .74rem; font-weight: 600; margin: 0 .3rem .36rem 0;
    border: 1px solid {BORDER};
  }}
  .cr-chip-num {{ background: rgba(37,125,224,.10); color: #175ba6; border-color: rgba(37,125,224,.26); }}
  .cr-chip-bin {{ background: rgba(244,114,48,.12); color: #a2450f; border-color: rgba(244,114,48,.30); }}

  /* ---- callouts ---- */
  .cr-note {{
    border-left: 3px solid {SERIES_1}; background: rgba(37,125,224,.055);
    padding: .82rem 1rem; border-radius: 0 10px 10px 0; margin: .5rem 0;
  }}
  .cr-note.warn {{ border-left-color: {WARNING}; background: rgba(251,179,21,.085); }}
  .cr-note.good {{ border-left-color: {GOOD};    background: rgba(10,172,35,.07); }}
  .cr-note p {{ margin: 0; font-size: .90rem; line-height: 1.58; }}
  .cr-note-title {{ font-weight: 680; color: {INK}; font-size: .90rem; margin-bottom: .22rem; }}

  /* ---- sidebar ---- */
  [data-testid="stSidebar"] {{ background: {SURFACE}; border-right: 1px solid {BORDER}; }}
  [data-testid="stSidebar"] .block-container {{ padding-top: 1.4rem; }}
  .cr-brand {{ font-weight: 700; font-size: 1.0rem; color: {INK}; letter-spacing: -.015em; }}
  .cr-brand-sub {{ font-size: .74rem; color: {INK_3}; margin-top: .12rem; letter-spacing: .02em; }}

  [data-testid="stSidebar"] [role="radiogroup"] label {{
    padding: .40rem .56rem; border-radius: 8px; margin-bottom: .10rem;
    transition: background .12s ease;
  }}
  [data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(37,125,224,.07); }}

  /* Streamlit's default inline-code green sits outside the palette. */
  code, .cr-card code, .cr-note code {{
    background: rgba(11,11,11,.045) !important;
    color: {INK} !important;
    padding: .08em .36em; border-radius: 5px;
    font-size: .88em; font-weight: 550;
    border: 1px solid {BORDER};
  }}

  /* ---- tables ---- */
  [data-testid="stDataFrame"] {{ border: 1px solid {BORDER}; border-radius: 10px; }}

  /* ---- tabs ---- */
  .stTabs [data-baseweb="tab-list"] {{ gap: 1.6rem; border-bottom: 1px solid {GRID}; }}
  .stTabs [data-baseweb="tab"] {{
    font-size: .92rem; font-weight: 600; color: {INK_2};
    padding-left: .1rem; padding-right: .1rem;
  }}
  .stTabs [aria-selected="true"] {{ color: {SERIES_1}; }}

  /* ---- hero number (risk calculator) ---- */
  .cr-hero {{
    background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 14px;
    padding: 1.35rem 1.5rem; box-shadow: 0 1px 3px rgba(16,24,40,.06);
  }}
  .cr-hero-value {{ font-size: 2.9rem; font-weight: 680; color: {INK}; line-height: 1; letter-spacing: -.02em; }}
  .cr-hero-label {{ font-size: .74rem; font-weight: 700; letter-spacing: .13em;
                    text-transform: uppercase; color: {INK_3}; margin-bottom: .5rem; }}
  .cr-hero-note {{ font-size: .86rem; color: {INK_2}; margin-top: .55rem; }}

  /* ---- risk pill ---- */
  .cr-pill {{ display:inline-flex; align-items:center; gap:.45rem;
             padding:.34rem .78rem; border-radius:999px; font-weight:660; font-size:.86rem; }}
</style>
"""


def tile(label: str, value: str, note: str = "", accent: bool = False) -> str:
    cls = "cr-tile cr-accent" if accent else "cr-tile"
    note_html = f'<div class="cr-tile-note">{note}</div>' if note else ""
    return (
        f'<div class="{cls}"><div class="cr-tile-label">{label}</div>'
        f'<div class="cr-tile-value">{value}</div>{note_html}</div>'
    )


def section(label: str) -> str:
    return f'<div class="cr-section">{label}</div>'


def note(title: str, body: str, kind: str = "") -> str:
    k = f" {kind}" if kind else ""
    return (
        f'<div class="cr-note{k}"><div class="cr-note-title">{title}</div>'
        f"<p>{body}</p></div>"
    )


def chips(features, binary_set) -> str:
    out = []
    for f in features:
        cls = "cr-chip-bin" if f in binary_set else "cr-chip-num"
        out.append(f'<span class="cr-chip {cls}">{f.replace("Feature_", "F")}</span>')
    return "".join(out)


def card(title: str, body: str, eyebrow: str = "") -> str:
    eb = f'<div class="cr-eyebrow">{eyebrow}</div>' if eyebrow else ""
    return f'<div class="cr-card">{eb}<h4>{title}</h4><p>{body}</p></div>'


def grid(cards: list[str], cols: int = 3) -> str:
    """Equal-height card row. `cards` are html strings from card()."""
    return f'<div class="cr-grid cr-grid-{cols} cr-fade">{"".join(cards)}</div>'
