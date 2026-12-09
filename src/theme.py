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

The chrome around the charts (neutrals, type, cards, motion) follows a quiet,
Apple-like system: a light grey page, white cards with soft shadows instead of
borders, system fonts with tight display tracking, segmented controls, and
ease-out motion that respects prefers-reduced-motion.
"""

from __future__ import annotations

from urllib.parse import quote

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
PAGE = "#f5f5f7"           # page plane
INK = "#1d1d1f"            # primary text
INK_2 = "#6e6e73"          # secondary text (axis, legend, labels) - 5:1 on white
INK_3 = "#86868b"          # tertiary, large or decorative text only
BODY = "#424245"           # paragraph text
ACCENT_TEXT = "#0a5fc2"    # blue for text on light tints - 5.3:1 on the page
GRID = "#e8e8ed"           # hairline gridline
AXIS = "#d2d2d7"           # baseline
BORDER = "rgba(0,0,0,0.08)"
NEUTRAL_MARK = "#d4d8dd"   # de-emphasised marks (rejected / context)

FONT = ('-apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI Variable Text", '
        '"Segoe UI", system-ui, Roboto, "Helvetica Neue", Arial, sans-serif')
FONT_DISPLAY = ('-apple-system, BlinkMacSystemFont, "SF Pro Display", '
                '"Segoe UI Variable Display", "Segoe UI", system-ui, Roboto, '
                '"Helvetica Neue", Arial, sans-serif')

# Sidebar toggle glyph (a window with a left pane), drawn with a CSS mask so it
# takes the button's text colour. Replaces Streamlit's double-chevron icons.
_SIDEBAR_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
    "stroke='black' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>"
    "<rect x='3' y='4.5' width='18' height='15' rx='3.5'/><path d='M9.5 4.5v15'/>"
    "<path d='M5.9 8.6h1.3M5.9 11.2h1.3'/></svg>"
)
SIDEBAR_ICON = "data:image/svg+xml," + quote(_SIDEBAR_SVG)


# Radio groups play two roles. The page menu (key="nav") is drawn as sidebar
# menu items; every other radio is a horizontal choice drawn as an Apple-style
# segmented control (used instead of dropdowns, whose search box accepts typing).
NAV = '.st-key-nav [role="radiogroup"]'
SEG = '[data-testid="stElementContainer"]:not(.st-key-nav) [data-testid="stRadio"] [role="radiogroup"]'

# The card around a Plotly chart goes on its element container. Streamlit fixes
# that box to the figure height and sizes the figure to whatever space is left
# inside it, so padding there shrinks the figure to fit. Padding on the chart
# element itself would push the figure down and clip its x-axis labels.
CHART = ('[data-testid="stElementContainer"]:has(> [data-testid="stFullScreenFrame"]'
         ' > [data-testid="stPlotlyChart"])')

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
  :root {{
    --cr-ease: cubic-bezier(.32, .72, 0, 1);        /* settle: sidebar, controls */
    --cr-ease-out: cubic-bezier(.22, 1, .36, 1);    /* entrances */
    --cr-shadow: 0 0 0 1px rgba(0,0,0,.035), 0 1px 2px rgba(0,0,0,.04), 0 6px 20px rgba(0,0,0,.045);
    --cr-shadow-lift: 0 0 0 1px rgba(0,0,0,.035), 0 2px 6px rgba(0,0,0,.05), 0 14px 36px rgba(0,0,0,.08);
    --cr-segment-bg: rgba(118,118,128,.12);
  }}

  /* ---- base ---- */
  html, body, [class*="st-"]:not([data-testid="stIconMaterial"]) {{ font-family: {FONT}; }}
  html {{ -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;
          text-rendering: optimizeLegibility; }}
  .stApp {{ background: {PAGE}; }}

  /* The broad font rule above also matches Streamlit's icon spans (their class
     starts with "st-"), which replaced the Material ligature font and rendered
     icon names as literal text. Restore the icon font explicitly. */
  [data-testid="stIconMaterial"],
  span.material-symbols-rounded,
  .material-icons, .material-icons-outlined {{
    font-family: "Material Symbols Rounded", "Material Icons" !important;
  }}

  /* ---- Streamlit chrome ----
     Hide Deploy, the main menu, the running indicator and the coloured top line,
     but keep the toolbar itself: in Streamlit 1.52 the button that reopens a
     collapsed sidebar lives inside it. Hiding the whole toolbar left no way to
     bring the sidebar back. The header is see-through and lets clicks pass,
     except on its buttons. */
  #MainMenu, footer,
  [data-testid="stAppDeployButton"], [data-testid="stMainMenu"],
  [data-testid="stToolbarActions"], [data-testid="stStatusWidget"],
  [data-testid="stDecoration"], [data-testid="stHeaderActionElements"] {{
    display: none !important;
  }}
  [data-testid="stHeader"] {{ background: transparent; pointer-events: none; }}
  [data-testid="stHeader"] button {{ pointer-events: auto; }}

  .block-container {{ padding-top: 3.6rem; padding-bottom: 5rem; max-width: 1240px; }}

  /* ---- type ---- */
  h1, h2, h3, h4, .cr-display {{
    font-family: {FONT_DISPLAY} !important; color: {INK};
    letter-spacing: -0.022em; font-weight: 650;
  }}
  h1 {{ font-size: clamp(2rem, 1.35rem + 1.7vw, 2.85rem); line-height: 1.07;
        font-weight: 700 !important; letter-spacing: -0.032em; }}
  h2 {{ font-size: 1.35rem; margin-top: .2rem; }}
  h3 {{ font-size: 1.08rem; }}
  p, li {{ color: {BODY}; font-size: 0.95rem; line-height: 1.6; }}
  [data-testid="stCaptionContainer"] p {{ color: {INK_2}; font-size: .82rem; }}
  [data-testid="stWidgetLabel"] p {{ color: {INK_2}; font-size: .84rem; font-weight: 500; }}
  a {{ color: {ACCENT_TEXT}; }}

  /* ---- page header ---- */
  .cr-head {{ margin-bottom: 2.4rem; }}
  .cr-eyebrow {{ font-size: .92rem; font-weight: 600; color: {ACCENT_TEXT};
                 letter-spacing: -.005em; margin-bottom: .45rem; }}
  .cr-sub {{ color: {INK_2}; font-size: 1.12rem; line-height: 1.5; max-width: 64ch;
             margin-top: .7rem; letter-spacing: -.01em; }}
  .cr-sub b, .cr-sub strong {{ color: {INK}; font-weight: 600; }}

  /* ---- section heading ---- */
  .cr-section {{
    font-family: {FONT_DISPLAY}; font-size: 1.28rem; font-weight: 650;
    letter-spacing: -.022em; color: {INK}; margin: 3rem 0 1rem;
  }}

  /* ---- equal-height card grid ---- */
  .cr-grid {{ display: grid; gap: 1rem; align-items: stretch; }}
  .cr-grid-3 {{ grid-template-columns: repeat(3, 1fr); }}
  .cr-grid-2 {{ grid-template-columns: repeat(2, 1fr); }}
  @media (max-width: 1100px) {{ .cr-grid-3, .cr-grid-2 {{ grid-template-columns: 1fr; }} }}

  /* ---- stat tiles ----
     One grid per row: equal columns (as many as fit, at least 160px each) and
     equal rows, so every tile is the same size even when one note wraps. */
  .cr-tiles {{
    display: grid; gap: .9rem; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    grid-auto-rows: 1fr;
  }}
  @media (max-width: 640px) {{ .cr-tiles {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .7rem; }} }}
  .cr-tile {{
    background: {SURFACE}; border-radius: 18px; padding: 1.1rem 1.25rem 1.2rem;
    height: 100%; box-sizing: border-box; box-shadow: var(--cr-shadow);
  }}
  .cr-tile-label {{ font-size: .8rem; font-weight: 500; color: {INK_2}; margin-bottom: .55rem; }}
  /* Greek letters must not be case-mapped - uppercase alpha reads as Latin "A". */
  .cr-tile-label .keep-case {{ text-transform: none; }}
  /* Shrink with the viewport so numbers fit their tile instead of splitting
     ("0.57" / "0"); long text values may still wrap rather than spill out. */
  .cr-tile-value {{
    font-family: {FONT_DISPLAY}; font-size: clamp(1.35rem, 0.95rem + 1.05vw, 2.05rem);
    font-weight: 650; color: {INK}; line-height: 1.05; letter-spacing: -.028em;
    font-variant-numeric: tabular-nums;
  }}
  .cr-tile-note {{ font-size: .8rem; color: {INK_2}; margin-top: .45rem; line-height: 1.4; }}
  .cr-accent .cr-tile-label {{ color: {ACCENT_TEXT}; }}
  .cr-accent .cr-tile-label::before {{
    content: ""; display: inline-block; width: 6px; height: 6px; border-radius: 50%;
    background: {SERIES_1}; margin: 0 .42rem .1rem 0; vertical-align: middle;
  }}
  @media (max-width: 1100px) {{ .cr-tile {{ padding: .9rem 1rem 1rem; }} }}

  /* ---- generic card ---- */
  .cr-card {{
    background: {SURFACE}; border-radius: 18px; padding: 1.45rem 1.5rem 1.5rem;
    box-shadow: var(--cr-shadow);
  }}
  .cr-card .cr-eyebrow {{ font-size: .8rem; margin-bottom: .7rem; font-variant-numeric: tabular-nums; }}
  .cr-card h4 {{ margin: 0 0 .55rem; font-size: 1.06rem; }}
  .cr-card p:last-child {{ margin-bottom: 0; }}

  /* ---- chips ---- */
  .cr-chip {{
    display: inline-block; padding: .22rem .62rem; border-radius: 999px;
    font-size: .76rem; font-weight: 600; margin: 0 .32rem .38rem 0;
  }}
  .cr-chip-num {{ background: rgba(37,125,224,.11); color: {ACCENT_TEXT}; }}
  .cr-chip-bin {{ background: rgba(244,114,48,.13); color: #9a420e; }}

  /* ---- callouts ---- */
  .cr-note {{
    background: rgba(37,125,224,.07); padding: .95rem 1.15rem;
    border-radius: 14px; margin: .6rem 0;
  }}
  .cr-note.warn {{ background: rgba(251,179,21,.13); }}
  .cr-note.good {{ background: rgba(10,172,35,.08); }}
  .cr-note p {{ margin: 0; font-size: .9rem; line-height: 1.58; }}
  .cr-note-title {{ font-weight: 650; color: {INK}; font-size: .92rem; margin-bottom: .25rem; }}

  code, .cr-card code, .cr-note code {{
    background: rgba(0,0,0,.05) !important; color: {INK} !important;
    padding: .08em .38em; border-radius: 6px; font-size: .88em; font-weight: 550;
  }}

  /* ---- charts, tables, images, expanders: white cards on the grey page ---- */
  {CHART} {{
    background: {SURFACE}; border-radius: 18px; padding: .9rem 1rem .7rem;
    box-shadow: var(--cr-shadow);
  }}
  [data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; box-shadow: var(--cr-shadow); }}
  [data-testid="stImage"] img {{ border-radius: 14px; }}
  [data-testid="stExpander"] details {{
    background: {SURFACE}; border: none; border-radius: 16px; box-shadow: var(--cr-shadow);
  }}
  [data-testid="stExpander"] summary {{ padding: .9rem 1.15rem; border-radius: 16px;
                                        transition: color .2s ease; }}
  [data-testid="stExpander"] summary:hover {{ color: {ACCENT_TEXT}; }}
  [data-testid="stExpander"] summary p {{ font-weight: 600; color: inherit; }}

  /* Bordered containers (st.container(border=True)) read as cards too. */
  div[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"][style*="border"],
  [data-testid="stVerticalBlockBorderWrapper"] {{
    background: {SURFACE}; border: none !important; border-radius: 20px !important;
    box-shadow: var(--cr-shadow); padding: 1.2rem 1.35rem 1.1rem !important;
  }}

  /* ---- segmented controls: horizontal radios and tabs ----
     Options sit side by side on one line; only a long list (4+ options, e.g.
     "Inspect feature") may wrap. In the narrow sidebar the control spans the
     full width and splits it into equal halves. */
  {SEG},
  .stTabs [data-baseweb="tab-list"] {{
    display: inline-flex; width: auto; flex-wrap: nowrap; gap: 2px; padding: 3px;
    border-radius: 11px; background: var(--cr-segment-bg); border: none;
  }}
  {SEG}:has(> label:nth-of-type(4)) {{ flex-wrap: wrap; }}
  [data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]),
  [data-testid="stSidebar"] [data-testid="stRadio"] {{ width: 100% !important; }}
  [data-testid="stSidebar"] {SEG} {{ display: flex; width: 100%; }}
  [data-testid="stSidebar"] {SEG} label {{
    flex: 1 1 0; min-width: 0; display: flex; justify-content: center; padding: .4rem .4rem !important;
  }}
  [data-testid="stSidebar"] {SEG} label p {{ font-size: .82rem !important; }}
  @media (max-width: 640px) {{
    [data-testid="stElementContainer"]:has(> [data-testid="stRadio"]),
    [data-testid="stRadio"] {{ width: 100% !important; }}
    {SEG}:not(:has(> label:nth-of-type(4))) {{ display: flex; width: 100%; align-items: stretch; }}
    {SEG}:not(:has(> label:nth-of-type(4))) label {{
      flex: 1 1 0; min-width: 0; display: flex; justify-content: center; padding: .42rem .5rem;
    }}
    {SEG}:not(:has(> label:nth-of-type(4))) label p {{
      white-space: normal; text-align: center; font-size: .8rem; line-height: 1.3;
    }}
  }}
  {SEG} label {{
    margin: 0; padding: .4rem 1rem; border-radius: 8px; cursor: pointer;
    transition: background .3s var(--cr-ease), box-shadow .3s var(--cr-ease);
  }}
  {SEG} label > div:first-child {{ display: none; }}
  {SEG} label p {{
    margin: 0; font-size: .86rem; font-weight: 500; color: {INK}; white-space: nowrap;
  }}
  {SEG} label:hover {{ background: rgba(255,255,255,.55); }}
  {SEG} label:has(input:checked),
  .stTabs [aria-selected="true"] {{
    background: {SURFACE} !important;
    box-shadow: 0 1px 3px rgba(0,0,0,.12), 0 0 0 .5px rgba(0,0,0,.04);
  }}
  {SEG} label:has(input:checked) p {{ font-weight: 600; }}
  {SEG} label:has(input:focus-visible) {{
    outline: 2px solid {SERIES_1}; outline-offset: 1px;
  }}
  .stTabs [data-baseweb="tab"] {{
    height: auto; padding: .42rem 1.05rem; margin: 0; border-radius: 8px; background: transparent;
    transition: background .3s var(--cr-ease), box-shadow .3s var(--cr-ease);
  }}
  .stTabs [data-baseweb="tab"] p {{ font-size: .86rem; font-weight: 500; color: {INK}; }}
  .stTabs [aria-selected="true"] p {{ font-weight: 600; }}
  .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
  .stTabs [data-baseweb="tab-panel"] {{ padding-top: 1.1rem; }}

  /* ---- buttons ---- */
  [data-testid="stBaseButton-secondary"] {{
    background: rgba(37,125,224,.10); border: none; color: {ACCENT_TEXT}; font-weight: 600;
    transition: background .2s ease, transform .2s var(--cr-ease);
  }}
  [data-testid="stBaseButton-secondary"]:hover {{ background: rgba(37,125,224,.16); color: {ACCENT_TEXT}; border: none; }}
  [data-testid="stBaseButton-secondary"]:active {{ transform: scale(.97); }}
  [data-testid="stBaseButton-secondary"] p {{ color: inherit; font-weight: 600; }}

  /* ---- sliders: white thumb with a soft shadow ---- */
  [data-testid="stSlider"] [role="slider"] {{
    background: {SURFACE}; width: 1.3rem; height: 1.3rem;
    box-shadow: 0 1px 4px rgba(0,0,0,.24), 0 0 0 .5px rgba(0,0,0,.1);
  }}
  [data-testid="stSliderThumbValue"] {{ color: {ACCENT_TEXT}; font-weight: 600; font-size: .78rem; }}

  /* ---- sidebar ---- */
  [data-testid="stSidebar"] {{
    background: rgba(251,251,253,.86);
    -webkit-backdrop-filter: saturate(180%) blur(20px); backdrop-filter: saturate(180%) blur(20px);
    border-right: 1px solid rgba(0,0,0,.06);
    transition: transform .5s var(--cr-ease), min-width .5s var(--cr-ease),
                max-width .5s var(--cr-ease) !important;
  }}
  [data-testid="stSidebar"] hr {{ margin: 1.3rem 0 1.1rem; border-color: rgba(0,0,0,.07); }}
  /* Brand row: the name on the left and the collapse button beside it on the
     right, both centred on one 30px line. The button is Streamlit's own, so it
     is pinned over the row; the name keeps clear of it with right padding. */
  [data-testid="stSidebarHeader"] {{
    position: absolute; top: var(--cr-brand-top); right: .55rem; z-index: 3;
    height: auto; min-height: 0; padding: 0; margin: 0;
  }}
  [data-testid="stLogoSpacer"] {{ display: none; }}
  [data-testid="stSidebar"] {{ --cr-brand-top: 1.15rem; }}
  [data-testid="stSidebarUserContent"] {{ padding-top: var(--cr-brand-top); }}

  .cr-brand-block {{ padding: 0 0 1.3rem .15rem; }}
  .cr-brand {{ font-family: {FONT_DISPLAY}; font-weight: 650; font-size: 1rem; color: {INK};
               letter-spacing: -.02em; line-height: 30px; height: 30px; white-space: nowrap;
               padding-right: 1.6rem; }}
  .cr-brand-sub {{ font-size: .74rem; color: {INK_2}; margin-top: .2rem; white-space: nowrap; }}
  .cr-facts {{ font-size: .78rem; color: {INK_2}; line-height: 1.7; padding: 0 .3rem; }}
  .cr-facts b {{ color: {INK}; font-weight: 600; }}
  .cr-facts .cr-facts-note {{ display: block; margin-top: .7rem; color: {INK_3}; }}

  /* Page navigation: the sidebar radio drawn as menu items. The option's
     first child is the radio dot; the checked input marks the active page. */
  .st-key-nav, .st-key-nav [data-testid="stRadio"] {{ width: 100% !important; }}
  {NAV} {{ gap: 2px; width: 100%; }}
  {NAV} label {{
    width: 100%; margin: 0; padding: .52rem .7rem; border-radius: 10px; cursor: pointer;
    transition: background .25s var(--cr-ease), transform .2s var(--cr-ease);
  }}
  {NAV} label > div:first-child {{ display: none; }}
  {NAV} label p {{
    margin: 0; font-size: .9rem; font-weight: 500; color: {INK};
    display: flex; align-items: center; gap: .7rem;
  }}
  {NAV} label span[role="img"] {{
    font-size: 1.2rem; color: {INK_2}; transition: color .25s ease;
  }}
  {NAV} label:hover {{ background: rgba(0,0,0,.045); }}
  {NAV} label:active {{ transform: scale(.985); }}
  {NAV} label:has(input:checked) {{ background: rgba(37,125,224,.12); }}
  {NAV} label:has(input:checked) p {{ color: {ACCENT_TEXT}; font-weight: 600; }}
  {NAV} label:has(input:checked) span[role="img"] {{ color: {SERIES_1}; }}
  {NAV} label:has(input:focus-visible) {{
    outline: 2px solid {SERIES_1}; outline-offset: 1px;
  }}

  /* ---- sidebar toggle: one sidebar glyph for both directions, always visible ---- */
  [data-testid="stSidebarCollapseButton"] {{ visibility: visible !important; display: block !important; }}
  [data-testid="stSidebarCollapseButton"] button,
  [data-testid="stExpandSidebarButton"] {{
    width: 30px; height: 30px; padding: 0; border-radius: 8px; color: {INK_2};
    display: grid; place-items: center;
    transition: background .2s ease, color .2s ease, box-shadow .2s ease, transform .2s var(--cr-ease);
  }}
  [data-testid="stSidebarCollapseButton"] button > span,
  [data-testid="stExpandSidebarButton"] > span {{ display: none !important; }}
  [data-testid="stSidebarCollapseButton"] button::before,
  [data-testid="stExpandSidebarButton"]::before {{
    content: ""; width: 20px; height: 20px; background: currentColor;
    -webkit-mask: url("{SIDEBAR_ICON}") center / contain no-repeat;
    mask: url("{SIDEBAR_ICON}") center / contain no-repeat;
  }}
  [data-testid="stSidebarCollapseButton"] button:hover {{ background: rgba(0,0,0,.05); color: {INK}; }}
  [data-testid="stExpandSidebarButton"] {{
    background: rgba(255,255,255,.78);
    -webkit-backdrop-filter: saturate(180%) blur(20px); backdrop-filter: saturate(180%) blur(20px);
    box-shadow: 0 0 0 1px rgba(0,0,0,.06), 0 4px 14px rgba(0,0,0,.08);
  }}
  [data-testid="stExpandSidebarButton"]:hover {{
    background: {SURFACE}; color: {INK};
    box-shadow: 0 0 0 1px rgba(0,0,0,.06), 0 8px 22px rgba(0,0,0,.12);
  }}
  [data-testid="stSidebarCollapseButton"] button:active,
  [data-testid="stExpandSidebarButton"]:active {{ transform: scale(.94); }}
  [data-testid="stSidebarCollapseButton"] button:focus-visible,
  [data-testid="stExpandSidebarButton"]:focus-visible {{ outline: 2px solid {SERIES_1}; outline-offset: 2px; }}

  /* ---- hero number (risk calculator) ---- */
  .cr-hero {{
    background: {SURFACE}; border-radius: 22px; padding: 1.6rem 1.75rem;
    box-shadow: var(--cr-shadow-lift);
  }}
  .cr-hero-label {{ font-size: .86rem; font-weight: 600; color: {INK_2}; margin-bottom: .55rem; }}
  .cr-hero-value {{
    font-family: {FONT_DISPLAY}; font-size: clamp(2.4rem, 1.7rem + 1.9vw, 3.5rem);
    font-weight: 700; color: {INK}; line-height: 1; letter-spacing: -.038em;
    font-variant-numeric: tabular-nums;
  }}
  .cr-hero-note {{ font-size: .9rem; color: {INK_2}; margin-top: .6rem; }}
  .cr-pill {{ display: inline-flex; align-items: center; gap: .45rem;
             padding: .36rem .82rem; border-radius: 999px; font-weight: 650; font-size: .86rem; }}

  /* ---- phones: clear the floating sidebar button ---- */
  @media (max-width: 640px) {{ .block-container {{ padding-top: 4.2rem; }} }}

  /* ---- motion ----
     Content rises in on mount; app/main.py restarts these on every page switch
     so a new page always enters the same way. */
  @media (prefers-reduced-motion: no-preference) {{
    .cr-head, .cr-tile, .cr-card, .cr-note, .cr-hero, .cr-section,
    {CHART}, [data-testid="stDataFrame"], [data-testid="stExpander"] {{
      animation: crRise .7s var(--cr-ease-out) both;
    }}
    .cr-tiles > :nth-child(2), .cr-grid > :nth-child(2) {{ animation-delay: .05s; }}
    .cr-tiles > :nth-child(3), .cr-grid > :nth-child(3) {{ animation-delay: .10s; }}
    .cr-tiles > :nth-child(4) {{ animation-delay: .15s; }}
    .cr-tiles > :nth-child(5) {{ animation-delay: .20s; }}
    @keyframes crRise {{
      from {{ opacity: 0; transform: translateY(10px); }}
      to   {{ opacity: 1; transform: none; }}
    }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: .01ms !important; transition-duration: .01ms !important; }}
  }}
</style>
"""


def tile(label: str, value: str, note: str = "", accent: bool = False) -> str:
    cls = "cr-tile cr-accent" if accent else "cr-tile"
    note_html = f'<div class="cr-tile-note">{note}</div>' if note else ""
    return (
        f'<div class="{cls}"><div class="cr-tile-label">{label}</div>'
        f'<div class="cr-tile-value">{value}</div>{note_html}</div>'
    )


def tile_row(tiles_html: list[str]) -> str:
    """A row of tiles from tile(), all the same width and height."""
    return f'<div class="cr-tiles">{"".join(tiles_html)}</div>'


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
    return f'<div class="cr-grid cr-grid-{cols}">{"".join(cards)}</div>'
