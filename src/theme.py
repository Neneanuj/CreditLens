"""Design system for the Credit Risk Workbench - dark "trading terminal" skin.

The chrome is a dark cockpit: a near-black navy plane with a faint instrument
grid, glass cards that sit on it with a hairline and a soft lift, a blue-to-aqua
accent gradient, and tabular monospace figures so columns of numbers line up the
way they do on a terminal. Motion is ease-out and respects prefers-reduced-motion.

Colour is not a taste call here - it is validated. The three categorical slots
(blue / orange / aqua) are the reference palette's dark steps, re-checked with
the palette validator against THIS surface (#111622, not the reference #191919),
under the strictest `--pairs all` pairlist:

    Lightness band      PASS   all inside L 0.48-0.70
    Chroma floor        PASS   all >= 0.1
    CVD separation      PASS   worst all-pairs dE 12.8 (deutan)
    Normal-vision floor PASS   worst all-pairs dE 19.4
    Contrast vs surface PASS   all >= 3:1

Two further pairs that share a chart were validated the same way:
  * blue vs CRITICAL red (ablation bars)      CVD dE 26.8, normal dE 33.5
  * blue vs NEUTRAL_MARK (full vs selected)   CVD dE 15.2, normal dE 15.4

NEUTRAL_MARK fails the chroma floor on purpose: it is the de-emphasised
"context / rejected" slot and is meant to read grey. It clears 3:1 on the
surface and clears the normal-vision floor against blue, and every chart that
uses it ships a legend plus direct value labels, so identity is never carried by
colour alone.

Text inks were checked for WCAG contrast on the card surface: INK 16.5:1,
BODY 11.2:1, INK_2 7.4:1, INK_3 6.0:1, and every tinted pill and callout was
checked against its own composited background (all >= 6.6:1).
"""

from __future__ import annotations

from urllib.parse import quote

# --- Categorical slots (fixed order, never cycled) -------------------------
SERIES_1 = "#338ced"   # blue
SERIES_2 = "#e76624"   # orange
SERIES_3 = "#00a888"   # aqua
CATEGORICAL = [SERIES_1, SERIES_2, SERIES_3]

# --- Status (reserved; always shipped with an icon or label) ---------------
GOOD = "#0aac23"
WARNING = "#fbb315"
CRITICAL = "#dc3c3d"
SUCCESS_TEXT = "#53c556"   # dark-mode success text step

# --- Surfaces and ink ------------------------------------------------------
SURFACE = "#111622"        # chart surface / card
ELEV = "#192134"           # raised: segmented thumb, hover, hover labels
PAGE = "#07090f"           # page plane
INK = "#f2f5fa"            # primary text      - 16.5:1 on SURFACE
INK_2 = "#9aa6bd"          # secondary text    -  7.4:1
INK_3 = "#8b95ab"          # tertiary text     -  6.0:1
BODY = "#c3ccdd"           # paragraph text    - 11.2:1
ACCENT_TEXT = "#6fb4ff"    # link / accent text -  8.3:1
GRID = "#222a3c"           # hairline gridline
AXIS = "#39425a"           # baseline
BORDER = "rgba(255,255,255,0.09)"
NEUTRAL_MARK = "#6b7689"   # de-emphasised marks (rejected / context) - 3.9:1

# --- Slots that used to be hard-coded in app/main.py -----------------------
# Light-mode swatches (#175ba6 / #a2450f) were dark-on-white; the dark skin
# wants the series steps themselves.
SWATCH_NUM = SERIES_1
SWATCH_BIN = SERIES_2

# Ordinal blue ramp for the LASSO path. On a dark surface the ramp must not go
# darker than step 600 (#1757ac, 2.5:1) or the first lines vanish into the card.
SEQ_RAMP = ["#1757ac", "#2370cd", "#338ced", "#519ced",
            "#6aabf1", "#84b9f3", "#9dc8f7", "#b6d5f8"]

# Risk pill: tint + text, each checked on its composited background.
RISK_HIGH_BG, RISK_HIGH_FG = "rgba(220,60,61,.18)", "#ff8a8b"    # 6.8:1
RISK_MOD_BG, RISK_MOD_FG = "rgba(251,179,21,.18)", "#fbb315"     # 7.0:1
RISK_LOW_BG, RISK_LOW_FG = "rgba(10,172,35,.16)", "#53c556"      # 6.6:1

FONT = ('-apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI Variable Text", '
        '"Segoe UI", system-ui, Roboto, "Helvetica Neue", Arial, sans-serif')
FONT_DISPLAY = ('-apple-system, BlinkMacSystemFont, "SF Pro Display", '
                '"Segoe UI Variable Display", "Segoe UI", system-ui, Roboto, '
                '"Helvetica Neue", Arial, sans-serif')
# Figures. Terminals align numbers; so does this.
FONT_MONO = ('ui-monospace, "SF Mono", SFMono-Regular, "JetBrains Mono", '
             '"Roboto Mono", Menlo, Consolas, monospace')

ACCENT_GRADIENT = f"linear-gradient(135deg, {SERIES_1} 0%, #4bb6e8 52%, {SERIES_3} 100%)"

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
# menu items; every other radio is a horizontal choice drawn as a segmented
# control (used instead of dropdowns, whose search box accepts typing).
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
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=INK_2),
        title_text="",
        margin=dict(l=8, r=8, t=8, b=8),
        xaxis=dict(
            gridcolor=GRID, zerolinecolor=AXIS, linecolor=AXIS,
            tickfont=dict(size=11, color=INK_2, family=FONT_MONO),
            title_font=dict(size=11, color=INK_2, family=FONT),
        ),
        yaxis=dict(
            gridcolor=GRID, zerolinecolor=AXIS, linecolor=AXIS,
            tickfont=dict(size=11, color=INK_2, family=FONT_MONO),
            title_font=dict(size=11, color=INK_2, family=FONT),
        ),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0,
            font=dict(size=11, color=INK_2),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=ELEV, bordercolor=BORDER,
            font=dict(family=FONT_MONO, size=12, color=INK),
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
    --cr-accent: {ACCENT_GRADIENT};
    --cr-hairline: 0 0 0 1px rgba(255,255,255,.07);
    --cr-inset: inset 0 1px 0 rgba(255,255,255,.055);
    --cr-shadow: var(--cr-hairline), var(--cr-inset),
                 0 1px 2px rgba(0,0,0,.45), 0 10px 30px rgba(0,0,0,.35);
    --cr-shadow-lift: 0 0 0 1px rgba(255,255,255,.11), var(--cr-inset),
                      0 2px 8px rgba(0,0,0,.5), 0 22px 54px rgba(0,0,0,.5);
    --cr-segment-bg: rgba(255,255,255,.055);
  }}

  /* ---- base plane: navy black + two ambient glows + a faint instrument grid.
     All of it lives in one background stack (no pseudo-element), so nothing is
     layered over Streamlit's own stacking contexts. */
  .stApp {{
    background:
      linear-gradient(rgba(255,255,255,.021) 1px, transparent 1px) 0 0 / 46px 46px,
      linear-gradient(90deg, rgba(255,255,255,.021) 1px, transparent 1px) 0 0 / 46px 46px,
      radial-gradient(1150px 620px at 10% -8%, rgba(51,140,237,.17), transparent 62%),
      radial-gradient(980px 520px at 94% -2%, rgba(0,168,136,.13), transparent 64%),
      {PAGE};
    background-attachment: fixed, fixed, fixed, fixed, fixed;
  }}

  html, body, [class*="st-"]:not([data-testid="stIconMaterial"]) {{ font-family: {FONT}; }}
  html {{ -webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;
          text-rendering: optimizeLegibility; }}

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

  /* ---- scrollbars ---- */
  * {{ scrollbar-color: rgba(255,255,255,.16) transparent; scrollbar-width: thin; }}
  ::-webkit-scrollbar {{ width: 11px; height: 11px; }}
  ::-webkit-scrollbar-track {{ background: transparent; }}
  ::-webkit-scrollbar-thumb {{
    background: rgba(255,255,255,.14); border-radius: 999px;
    border: 3px solid transparent; background-clip: content-box;
  }}
  ::-webkit-scrollbar-thumb:hover {{ background: rgba(255,255,255,.26); background-clip: content-box; }}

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
  [data-testid="stWidgetLabel"] p {{
    color: {INK_2}; font-size: .74rem; font-weight: 600;
    text-transform: uppercase; letter-spacing: .09em;
  }}
  /* The only st.tabs in the app wraps the Risk Calculator's driver controls,
     whose widget labels are feature names. Those keep their own case. */
  [data-baseweb="tab-panel"] [data-testid="stWidgetLabel"] p {{
    text-transform: none; letter-spacing: .04em; font-family: {FONT_MONO};
  }}
  a {{ color: {ACCENT_TEXT}; }}
  .katex, .katex .mord, .katex .mbin, .katex .mrel {{ color: {INK}; }}

  /* ---- page header ---- */
  .cr-head {{ margin-bottom: 2.4rem; }}
  .cr-eyebrow {{
    font-size: .72rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase;
    font-family: {FONT_MONO}; margin-bottom: .6rem;
    background: var(--cr-accent); -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; color: {ACCENT_TEXT};
    display: inline-block;
  }}
  .cr-head h1 {{
    background: linear-gradient(180deg, {INK} 28%, #9fb2cf 130%);
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .cr-sub {{ color: {INK_2}; font-size: 1.12rem; line-height: 1.55; max-width: 64ch;
             margin-top: .7rem; letter-spacing: -.01em; }}
  .cr-sub b, .cr-sub strong {{ color: {INK}; font-weight: 600; }}

  /* ---- section heading: accent bar, label, rule running to the edge ---- */
  .cr-section {{
    display: flex; align-items: center; gap: .75rem;
    font-family: {FONT_DISPLAY}; font-size: 1.22rem; font-weight: 650;
    letter-spacing: -.022em; color: {INK}; margin: 3rem 0 1.05rem;
  }}
  .cr-section::before {{
    content: ""; flex: 0 0 auto; width: 3px; height: 1.15em;
    border-radius: 2px; background: var(--cr-accent);
  }}
  .cr-section::after {{
    content: ""; flex: 1 1 auto; height: 1px; min-width: 1rem;
    background: linear-gradient(90deg, rgba(255,255,255,.13), rgba(255,255,255,0));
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
    position: relative; overflow: hidden;
    background: linear-gradient(180deg, rgba(255,255,255,.028), rgba(255,255,255,0) 58%), {SURFACE};
    border-radius: 18px; padding: 1.1rem 1.25rem 1.2rem;
    height: 100%; box-sizing: border-box; box-shadow: var(--cr-shadow);
    transition: transform .4s var(--cr-ease), box-shadow .4s var(--cr-ease);
  }}
  .cr-tile:hover {{ transform: translateY(-2px); box-shadow: var(--cr-shadow-lift); }}
  .cr-tile-label {{
    font-size: .71rem; font-weight: 600; color: {INK_2}; margin-bottom: .6rem;
    text-transform: uppercase; letter-spacing: .085em;
  }}
  /* Greek letters must not be case-mapped - uppercase alpha reads as Latin "A". */
  .cr-tile-label .keep-case {{ text-transform: none; }}
  /* Shrink with the viewport so numbers fit their tile instead of splitting
     ("0.57" / "0"); long text values may still wrap rather than spill out. */
  .cr-tile-value {{
    font-family: {FONT_MONO}; font-size: clamp(1.3rem, 0.92rem + 1.0vw, 1.95rem);
    font-weight: 600; color: {INK}; line-height: 1.08; letter-spacing: -.02em;
    font-variant-numeric: tabular-nums;
  }}
  .cr-tile-note {{ font-size: .79rem; color: {INK_2}; margin-top: .5rem; line-height: 1.45; }}
  .cr-accent::before {{
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: var(--cr-accent);
  }}
  .cr-accent .cr-tile-label {{ color: {ACCENT_TEXT}; }}
  .cr-accent .cr-tile-value {{ text-shadow: 0 0 26px rgba(51,140,237,.3); }}
  @media (max-width: 1100px) {{ .cr-tile {{ padding: .9rem 1rem 1rem; }} }}

  /* ---- generic card ---- */
  .cr-card {{
    background: linear-gradient(180deg, rgba(255,255,255,.028), rgba(255,255,255,0) 58%), {SURFACE};
    border-radius: 18px; padding: 1.45rem 1.5rem 1.5rem;
    box-shadow: var(--cr-shadow);
    transition: transform .4s var(--cr-ease), box-shadow .4s var(--cr-ease);
  }}
  .cr-card:hover {{ transform: translateY(-2px); box-shadow: var(--cr-shadow-lift); }}
  .cr-card .cr-eyebrow {{ font-size: .7rem; margin-bottom: .75rem; font-variant-numeric: tabular-nums; }}
  .cr-card h4 {{ margin: 0 0 .55rem; font-size: 1.06rem; }}
  .cr-card p:last-child {{ margin-bottom: 0; }}

  /* ---- chips ---- */
  .cr-chip {{
    display: inline-block; padding: .24rem .64rem; border-radius: 8px;
    font-family: {FONT_MONO}; font-size: .74rem; font-weight: 600;
    margin: 0 .32rem .38rem 0; letter-spacing: .01em;
  }}
  .cr-chip-num {{ background: rgba(51,140,237,.16); color: #8cc2ff;
                  box-shadow: inset 0 0 0 1px rgba(51,140,237,.28); }}
  .cr-chip-bin {{ background: rgba(231,102,36,.18); color: #ff9f6b;
                  box-shadow: inset 0 0 0 1px rgba(231,102,36,.30); }}

  /* ---- callouts ---- */
  .cr-note {{
    background: rgba(51,140,237,.10); padding: .95rem 1.15rem;
    border-radius: 14px; margin: .6rem 0;
    box-shadow: inset 0 0 0 1px rgba(51,140,237,.20);
  }}
  .cr-note.warn {{ background: rgba(251,179,21,.12); box-shadow: inset 0 0 0 1px rgba(251,179,21,.24); }}
  .cr-note.good {{ background: rgba(10,172,35,.11); box-shadow: inset 0 0 0 1px rgba(10,172,35,.26); }}
  .cr-note p {{ margin: 0; font-size: .9rem; line-height: 1.58; }}
  .cr-note-title {{ font-weight: 650; color: {INK}; font-size: .92rem; margin-bottom: .25rem; }}

  code, .cr-card code, .cr-note code {{
    background: rgba(255,255,255,.08) !important; color: {INK} !important;
    font-family: {FONT_MONO} !important;
    padding: .08em .38em; border-radius: 6px; font-size: .86em; font-weight: 500;
  }}

  /* ---- charts, tables, images, expanders: glass cards on the dark plane ----
     The card goes on the element container, not the chart element: padding on
     the chart itself pushes the figure down and clips its x-axis labels. No
     overflow:hidden here for the same reason. */
  {CHART} {{
    background: linear-gradient(180deg, rgba(255,255,255,.028), rgba(255,255,255,0) 58%), {SURFACE};
    border-radius: 18px; padding: .9rem 1rem .7rem;
    box-shadow: var(--cr-shadow);
  }}
  [data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; box-shadow: var(--cr-shadow); }}
  [data-testid="stImage"] img {{ border-radius: 14px; }}
  [data-testid="stExpander"] details {{
    background: linear-gradient(180deg, rgba(255,255,255,.028), rgba(255,255,255,0) 58%), {SURFACE};
    border: none; border-radius: 16px; box-shadow: var(--cr-shadow);
  }}
  [data-testid="stExpander"] summary {{ padding: .9rem 1.15rem; border-radius: 16px;
                                        transition: color .2s ease; }}
  [data-testid="stExpander"] summary:hover {{ color: {ACCENT_TEXT}; }}
  [data-testid="stExpander"] summary p {{ font-weight: 600; color: inherit; }}

  /* Bordered containers (st.container(border=True)) read as cards too. */
  div[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"][style*="border"],
  [data-testid="stVerticalBlockBorderWrapper"] {{
    background: linear-gradient(180deg, rgba(255,255,255,.028), rgba(255,255,255,0) 58%), {SURFACE};
    border: none !important; border-radius: 20px !important;
    box-shadow: var(--cr-shadow); padding: 1.2rem 1.35rem 1.1rem !important;
  }}

  /* ---- segmented controls: horizontal radios and tabs ----
     Options sit side by side on one line; only a long list (4+ options, e.g.
     "Inspect feature") may wrap. In the narrow sidebar the control spans the
     full width and splits it into equal halves. */
  {SEG},
  .stTabs [data-baseweb="tab-list"] {{
    display: inline-flex; width: auto; flex-wrap: nowrap; gap: 2px; padding: 3px;
    border-radius: 11px; background: var(--cr-segment-bg);
    box-shadow: inset 0 0 0 1px rgba(255,255,255,.06); border: none;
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
    margin: 0; font-size: .86rem; font-weight: 500; color: {INK_2}; white-space: nowrap;
  }}
  {SEG} label:hover {{ background: rgba(255,255,255,.06); }}
  {SEG} label:hover p {{ color: {INK}; }}
  {SEG} label:has(input:checked),
  .stTabs [aria-selected="true"] {{
    background: {ELEV} !important;
    box-shadow: 0 1px 3px rgba(0,0,0,.5), inset 0 0 0 1px rgba(255,255,255,.10);
  }}
  {SEG} label:has(input:checked) p,
  .stTabs [aria-selected="true"] p {{ font-weight: 600; color: {INK}; }}
  {SEG} label:has(input:focus-visible) {{
    outline: 2px solid {SERIES_1}; outline-offset: 1px;
  }}
  .stTabs [data-baseweb="tab"] {{
    height: auto; padding: .42rem 1.05rem; margin: 0; border-radius: 8px; background: transparent;
    transition: background .3s var(--cr-ease), box-shadow .3s var(--cr-ease);
  }}
  .stTabs [data-baseweb="tab"] p {{ font-size: .86rem; font-weight: 500; color: {INK_2}; }}
  .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
  .stTabs [data-baseweb="tab-panel"] {{ padding-top: 1.1rem; }}

  /* ---- buttons ---- */
  [data-testid="stBaseButton-secondary"] {{
    background: rgba(51,140,237,.14); border: none; color: {ACCENT_TEXT}; font-weight: 600;
    box-shadow: inset 0 0 0 1px rgba(51,140,237,.30);
    transition: background .2s ease, transform .2s var(--cr-ease), box-shadow .2s ease;
  }}
  [data-testid="stBaseButton-secondary"]:hover {{
    background: rgba(51,140,237,.24); color: #9ccaff; border: none;
    box-shadow: inset 0 0 0 1px rgba(51,140,237,.5), 0 6px 20px rgba(51,140,237,.18);
  }}
  [data-testid="stBaseButton-secondary"]:active {{ transform: scale(.97); }}
  [data-testid="stBaseButton-secondary"] p {{ color: inherit; font-weight: 600; }}

  /* ---- sliders ---- */
  [data-testid="stSlider"] [role="slider"] {{
    background: {INK}; width: 1.25rem; height: 1.25rem;
    box-shadow: 0 1px 6px rgba(0,0,0,.6), 0 0 0 1px rgba(255,255,255,.2),
                0 0 16px rgba(51,140,237,.45);
  }}
  [data-testid="stSliderThumbValue"] {{
    color: {ACCENT_TEXT}; font-family: {FONT_MONO}; font-weight: 600; font-size: .76rem;
    font-variant-numeric: tabular-nums;
  }}
  [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"] {{
    color: {INK_3}; font-family: {FONT_MONO}; font-size: .72rem;
  }}

  /* ---- sidebar ---- */
  [data-testid="stSidebar"] {{
    background: rgba(9,12,20,.82);
    -webkit-backdrop-filter: saturate(160%) blur(22px); backdrop-filter: saturate(160%) blur(22px);
    border-right: 1px solid rgba(255,255,255,.07);
    transition: transform .5s var(--cr-ease), min-width .5s var(--cr-ease),
                max-width .5s var(--cr-ease) !important;
  }}
  [data-testid="stSidebar"] hr {{ margin: 1.3rem 0 1.1rem; border-color: rgba(255,255,255,.08); }}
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
  .cr-brand-sub {{ font-size: .72rem; color: {INK_3}; margin-top: .22rem;
                   white-space: nowrap; letter-spacing: .015em; }}
  .cr-facts {{ font-size: .78rem; color: {INK_2}; line-height: 1.75; padding: 0 .3rem; }}
  .cr-facts b {{ color: {INK}; font-weight: 600; font-family: {FONT_MONO};
                 font-variant-numeric: tabular-nums; }}
  .cr-facts .cr-facts-note {{ display: block; margin-top: .7rem; color: {INK_3}; }}

  /* Page navigation: the sidebar radio drawn as menu items. The option's
     first child is the radio dot; the checked input marks the active page. */
  .st-key-nav, .st-key-nav [data-testid="stRadio"] {{ width: 100% !important; }}
  {NAV} {{ gap: 2px; width: 100%; }}
  {NAV} label {{
    position: relative; width: 100%; margin: 0; padding: .55rem .7rem;
    border-radius: 10px; cursor: pointer; overflow: hidden;
    transition: background .25s var(--cr-ease), transform .2s var(--cr-ease);
  }}
  {NAV} label > div:first-child {{ display: none; }}
  {NAV} label p {{
    margin: 0; font-size: .9rem; font-weight: 500; color: {INK_2};
    display: flex; align-items: center; gap: .7rem;
  }}
  {NAV} label span[role="img"] {{
    font-size: 1.2rem; color: {INK_3}; transition: color .25s ease;
  }}
  {NAV} label:hover {{ background: rgba(255,255,255,.055); }}
  {NAV} label:hover p {{ color: {INK}; }}
  {NAV} label:active {{ transform: scale(.985); }}
  {NAV} label:has(input:checked) {{
    background: linear-gradient(90deg, rgba(51,140,237,.22), rgba(51,140,237,.04));
  }}
  {NAV} label:has(input:checked)::before {{
    content: ""; position: absolute; left: 0; top: 18%; bottom: 18%;
    width: 3px; border-radius: 0 3px 3px 0; background: var(--cr-accent);
  }}
  {NAV} label:has(input:checked) p {{ color: {INK}; font-weight: 650; }}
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
  [data-testid="stSidebarCollapseButton"] button:hover {{ background: rgba(255,255,255,.08); color: {INK}; }}
  [data-testid="stExpandSidebarButton"] {{
    background: rgba(17,22,34,.9);
    -webkit-backdrop-filter: saturate(160%) blur(20px); backdrop-filter: saturate(160%) blur(20px);
    box-shadow: 0 0 0 1px rgba(255,255,255,.12), 0 6px 20px rgba(0,0,0,.6);
  }}
  [data-testid="stExpandSidebarButton"]:hover {{
    background: {ELEV}; color: {INK};
    box-shadow: 0 0 0 1px rgba(255,255,255,.2), 0 10px 26px rgba(0,0,0,.7);
  }}
  [data-testid="stSidebarCollapseButton"] button:active,
  [data-testid="stExpandSidebarButton"]:active {{ transform: scale(.94); }}
  [data-testid="stSidebarCollapseButton"] button:focus-visible,
  [data-testid="stExpandSidebarButton"]:focus-visible {{ outline: 2px solid {SERIES_1}; outline-offset: 2px; }}

  /* ---- hero number (risk calculator): gradient-ringed glass ---- */
  .cr-hero {{
    position: relative;
    background: linear-gradient(180deg, rgba(255,255,255,.05), rgba(255,255,255,0) 55%), {ELEV};
    border-radius: 22px; padding: 1.6rem 1.75rem;
    box-shadow: var(--cr-inset), 0 2px 10px rgba(0,0,0,.5), 0 24px 60px rgba(0,0,0,.55);
  }}
  .cr-hero::before {{
    content: ""; position: absolute; inset: 0; border-radius: 22px; padding: 1px;
    background: var(--cr-accent); pointer-events: none;
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor; mask-composite: exclude;
  }}
  .cr-hero-label {{
    font-family: {FONT_MONO}; font-size: .7rem; font-weight: 600; color: {INK_2};
    margin-bottom: .6rem; text-transform: uppercase; letter-spacing: .13em;
  }}
  .cr-hero-value {{
    font-family: {FONT_MONO}; font-size: clamp(2.2rem, 1.55rem + 1.8vw, 3.2rem);
    font-weight: 650; color: {INK}; line-height: 1; letter-spacing: -.03em;
    font-variant-numeric: tabular-nums; text-shadow: 0 0 36px rgba(51,140,237,.4);
  }}
  .cr-hero-note {{ font-size: .88rem; color: {INK_2}; margin-top: .6rem; }}
  .cr-pill {{ display: inline-flex; align-items: center; gap: .45rem;
             padding: .36rem .82rem; border-radius: 999px; font-weight: 650; font-size: .84rem;
             font-family: {FONT_MONO}; letter-spacing: .02em; }}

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
