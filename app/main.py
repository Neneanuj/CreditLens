"""Credit Risk Workbench — Streamlit UI.

Guideline item 3. Five screens:

  Overview            what the project is and what was found
  Data Explorer       the dataset and its univariate signal
  Feature Selection   Ridge / LASSO / ElasticNet / LARS + stability selection
  Model Performance   Random Forest vs XGBoost, full vs selected features
  Risk Calculator     live PD / LGD prediction and Expected Loss

Everything is read from artifacts/ produced by the three notebooks, so the app
starts instantly and shows exactly the numbers the notebooks reported.

Run:  .venv/bin/streamlit run app/main.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import (  # noqa: E402
    ALL_FEATURES,
    BINARY_FEATURES,
    DEFAULT_EAD,
    NUMERIC_FEATURES,
    RESULTS_DIR,
    TARGET_SHORT,
    TARGETS,
)
from src.data import load_raw, load_split  # noqa: E402
from src.training import load_model  # noqa: E402

PD_COL, LGD_COL = TARGETS
ACCENT = "#C44E52"
ACCENT2 = "#4C72B0"

st.set_page_config(
    page_title="Credit Risk Workbench",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 2.2rem; padding-bottom: 3rem;}
      [data-testid="stMetricValue"] {font-size: 1.7rem;}
      .caption {color:#6b7280; font-size:0.86rem; line-height:1.45;}
      h1, h2, h3 {letter-spacing:-0.01em;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Cached loaders
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def get_raw() -> pd.DataFrame:
    return load_raw()


@st.cache_data(show_spinner=False)
def get_selected() -> dict:
    return json.loads((RESULTS_DIR / "selected_features.json").read_text())


@st.cache_data(show_spinner=False)
def get_csv(name: str, index_col=0) -> pd.DataFrame | None:
    p = RESULTS_DIR / name
    if not p.exists():
        return None
    return pd.read_csv(p, index_col=index_col)


@st.cache_resource(show_spinner=False)
def get_model(model_name: str, target: str, feature_set: str = "selected"):
    return load_model(model_name, target, feature_set)


@st.cache_data(show_spinner=False)
def get_test_frame(target: str):
    X_tr, X_te, y_tr, y_te = load_split(target)
    return X_tr, X_te, y_tr, y_te


def artifacts_ready() -> tuple[bool, list[str]]:
    needed = [
        RESULTS_DIR / "selected_features.json",
        RESULTS_DIR / "tree_model_results.csv",
        RESULTS_DIR / "eda_correlation_screen.csv",
    ]
    missing = [p.name for p in needed if not p.exists()]
    return (not missing), missing


def caption(text: str) -> None:
    st.markdown(f'<p class="caption">{text}</p>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

st.sidebar.title("Credit Risk Workbench")
st.sidebar.caption("INFO7374 · Trading System Engineering")

PAGES = [
    "Overview",
    "Data Explorer",
    "Feature Selection",
    "Model Performance",
    "Risk Calculator",
]
page = st.sidebar.radio("Navigate", PAGES, label_visibility="collapsed")

ok, missing = artifacts_ready()
if not ok:
    st.sidebar.error("Missing artifacts:\n\n" + "\n".join(f"- `{m}`" for m in missing))
    st.sidebar.caption("Run the notebooks in order to regenerate them.")

st.sidebar.divider()
st.sidebar.caption(
    "Data: 1,000 synthetic borrowers × 200 features.\n\n"
    "Models are pre-trained; the test split is held out and scored once."
)


# ---------------------------------------------------------------------------
# Page: Overview
# ---------------------------------------------------------------------------

def page_overview() -> None:
    st.title("Credit Risk Workbench")
    st.markdown(
        "Predicting **Probability of Default (PD)** and **Loss Given Default "
        "(LGD)** for 1,000 synthetic loans, and combining them into the number "
        "a lender actually prices against:"
    )
    st.latex(r"\text{Expected Loss} = PD \times LGD \times EAD")

    df = get_raw()
    sel = get_selected()["features"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Borrowers", f"{len(df):,}")
    c2.metric("Features available", "200")
    c3.metric("Features used — PD", len(sel[PD_COL]), delta=f"−{200-len(sel[PD_COL])}")
    c4.metric("Features used — LGD", len(sel[LGD_COL]), delta=f"−{200-len(sel[LGD_COL])}")

    st.divider()

    left, right = st.columns([3, 2])
    with left:
        st.subheader("What this project does")
        st.markdown(
            """
            **1 · Feature selection.** Ridge, LASSO, ElasticNet and Least Angle
            Regression are fit for each target. Because a single LASSO fit is an
            unstable estimate of a feature *set*, the final choice is made by
            **bootstrap stability selection** — 300 refits on random 50%
            subsamples, keeping only what survives ≥ 80% of them.

            **2 · Tree ensembles.** Random Forest and XGBoost are tuned for each
            target, on both the full 200 features and the selected subset.

            **3 · This interface.** Explore the data, inspect what was selected
            and why, compare every model, and price a loan live.
            """
        )

    with right:
        st.subheader("Headline findings")
        st.markdown(
            f"""
            - **PD and LGD are independent** (r = −0.035) and driven by
              **completely disjoint** feature sets.
            - Selection cuts **200 features to {len(sel[PD_COL])} (PD)** and
              **{len(sel[LGD_COL])} (LGD)** — and accuracy *improves*.
            - **Ridge cannot select**, and in a sparse 200-feature problem that
              costs it real accuracy. It is the control, not a competitor.
            """
        )

    st.divider()
    st.subheader("The selected drivers")
    a, b = st.columns(2)
    screen = get_csv("eda_correlation_screen.csv")
    for col, target in zip((a, b), TARGETS):
        with col:
            st.markdown(f"**{TARGET_SHORT[target]}** — {target}")
            rows = []
            for f in sel[target]:
                rows.append(
                    {
                        "Feature": f,
                        "Type": "binary" if f in BINARY_FEATURES else "numeric",
                        "Univariate r": round(float(screen.loc[f, f"corr_{target}"]), 3),
                    }
                )
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


# ---------------------------------------------------------------------------
# Page: Data Explorer
# ---------------------------------------------------------------------------

def page_data() -> None:
    st.title("Data Explorer")
    df = get_raw()

    st.subheader("Target distributions")
    c1, c2 = st.columns(2)
    for col, target, colr in zip((c1, c2), TARGETS, (ACCENT, ACCENT2)):
        with col:
            fig = px.histogram(df, x=target, nbins=45, color_discrete_sequence=[colr])
            fig.add_vline(
                x=float(df[target].mean()),
                line_dash="dash",
                line_color="black",
                annotation_text=f"mean {df[target].mean():.3f}",
            )
            fig.update_layout(
                height=320, margin=dict(l=10, r=10, t=40, b=10),
                title=f"{TARGET_SHORT[target]} — {target}", bargap=0.03,
            )
            st.plotly_chart(fig, use_container_width=True)

    r = df[PD_COL].corr(df[LGD_COL])
    st.info(
        f"**PD and LGD are essentially uncorrelated (r = {r:+.3f}).** "
        "They are driven by different features, so they are modelled "
        "independently rather than jointly."
    )

    st.divider()
    st.subheader("Univariate signal screen")
    caption(
        "Pearson correlation of every feature against the chosen target. The "
        "shaded band is ±1.96/√n ≈ ±0.062 — where a pure-noise feature's "
        "correlation would land 95% of the time. Note this screen is linear, so "
        "it understates any feature that acts only through curvature."
    )

    target = st.selectbox(
        "Target", TARGETS, format_func=lambda t: f"{TARGET_SHORT[t]} — {t}"
    )
    k = st.slider("Features to show", 5, 40, 15)

    screen = get_csv("eda_correlation_screen.csv")
    key = "abs_PD" if target == PD_COL else "abs_LGD"
    top = screen.sort_values(key, ascending=False).head(k)
    noise = 1.96 / np.sqrt(len(df))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=top[f"corr_{target}"],
            y=top.index,
            orientation="h",
            marker_color=[ACCENT2 if t == "numeric" else "#DD8452" for t in top["kind"]],
        )
    )
    fig.add_vrect(x0=-noise, x1=noise, fillcolor="grey", opacity=0.18, line_width=0)
    fig.update_layout(
        height=28 * k + 110,
        margin=dict(l=10, r=10, t=30, b=10),
        yaxis=dict(autorange="reversed"),
        xaxis_title="Pearson correlation with target",
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Scale audit — why standardization is mandatory"):
        scale = get_csv("eda_scale_audit.csv")
        if scale is not None:
            ratio = scale["std"].max() / scale["std"].min()
            st.markdown(
                f"The 100 numeric features span standard deviations from "
                f"**{scale['std'].min():.2f} to {scale['std'].max():.2f}** — a "
                f"**{ratio:.0f}× range**. L1/L2 penalties act on raw coefficient "
                "magnitude, so without standardization the penalty would fall "
                "almost entirely on the small-scale columns. Every penalized "
                "model here is wrapped in a `Pipeline(StandardScaler → model)`, "
                "refit inside each CV fold."
            )
            st.dataframe(scale.head(5).round(3), use_container_width=True)

    with st.expander("Raw data"):
        st.dataframe(df.head(200), use_container_width=True, height=400)


# ---------------------------------------------------------------------------
# Page: Feature Selection
# ---------------------------------------------------------------------------

def page_selection() -> None:
    st.title("Feature Selection")
    caption(
        "Guideline item 1 — Ridge, LASSO, ElasticNet and Least Angle Regression, "
        "with bootstrap stability selection deciding the final set."
    )

    target = st.selectbox(
        "Target", TARGETS, format_func=lambda t: f"{TARGET_SHORT[t]} — {t}"
    )
    tag = TARGET_SHORT[target]
    sel = get_selected()
    feats = sel["features"][target]

    perf = get_csv(f"selector_performance_{tag}.csv")
    stab = get_csv(f"stability_{tag}.csv")

    c1, c2, c3 = st.columns(3)
    c1.metric("Features retained", f"{len(feats)} / 200")
    c2.metric("Stability threshold", f"{sel['threshold']:.0%}")
    c3.metric("Bootstrap subsamples", sel["n_boot"])

    st.divider()
    st.subheader("Selector comparison")
    if perf is not None:
        show = perf[["n_selected", "alpha", "CV_RMSE_mean", "CV_MAE_mean", "CV_R2_mean"]]
        show = show.rename(
            columns={
                "n_selected": "Features kept",
                "alpha": "CV-chosen α",
                "CV_RMSE_mean": "CV RMSE",
                "CV_MAE_mean": "CV MAE",
                "CV_R2_mean": "CV R²",
            }
        )
        st.dataframe(show.round(4), use_container_width=True)
        st.markdown(
            "**Ridge keeps all 200 features and performs worst.** L2 shrinks "
            "coefficients but never to zero, so it cannot select — and the ~190 "
            "noise features each add a little variance to every prediction. "
            "ElasticNet's cross-validation independently chose `l1_ratio = 1.0`, "
            "meaning it *became* LASSO: with no correlated feature groups in "
            "this data, its ridge component had nothing to do."
        )

    st.divider()
    st.subheader("Bootstrap stability selection")
    caption(
        "Each selector was refit on hundreds of random 50% subsamples, with the "
        "penalty re-chosen every time. The bar is the fraction of subsamples in "
        "which the feature kept a non-zero coefficient."
    )

    if stab is not None:
        top = stab.sort_values("LASSO", ascending=False).head(18)
        thr = sel["threshold"]
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                x=top["LASSO"],
                y=top.index,
                orientation="h",
                marker_color=["#55A868" if v >= thr else "#C44E52" for v in top["LASSO"]],
            )
        )
        fig.add_vline(x=thr, line_dash="dash", line_color="black")
        fig.update_layout(
            height=560, margin=dict(l=10, r=10, t=30, b=10),
            yaxis=dict(autorange="reversed"),
            xaxis_title="fraction of subsamples retaining the feature",
            xaxis_range=[0, 1.03],
        )
        st.plotly_chart(fig, use_container_width=True)

        if target == PD_COL:
            st.warning(
                "**An honest caveat — and how it resolved.** `Feature_95` "
                "survives 81% of subsamples against an 80% threshold, with "
                "`Feature_104` (74%) and `Feature_64` (72%) just below. The cut "
                "slices through a shoulder here, not a clean gap.\n\n"
                "The drop-column ablation in notebook 03 settled it: removing "
                "`Feature_95` changes CV RMSE by −0.0018 — zero within noise, and "
                "the same magnitude as adding a feature known to be pure noise. "
                "**PD really has 7 drivers, not 8.** The 8-feature set is kept as "
                "the headline result because the 0.80 rule was fixed in advance "
                "and revising it after seeing test numbers would bias the reported "
                "performance. `Feature_95` costs nothing to carry."
            )
        else:
            st.success(
                "**A clean separation.** Five features sit at 98–100%, then the "
                "next candidate drops to 66%. Nothing lies near the threshold, "
                "so the cut is unambiguous."
            )

    st.divider()
    st.subheader("Final feature set")
    cons = get_csv(f"selection_consensus_{tag}.csv")
    if cons is not None:
        st.dataframe(cons.loc[feats].round(3), use_container_width=True)

    st.image(
        str(Path(__file__).resolve().parents[1] / "artifacts/figures/02_regularization_paths.png"),
        caption="Regularization paths — read right to left: as the penalty relaxes, "
                "features enter one at a time. Order of entry ranks usefulness.",
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Page: Model Performance
# ---------------------------------------------------------------------------

def page_performance() -> None:
    st.title("Model Performance")
    caption(
        "Guideline item 2 — Random Forest and XGBoost, tuned by randomized "
        "search over K-fold CV, for each target and each feature set. "
        "Test metrics come from the 20% split held out since the beginning."
    )

    res = get_csv("tree_model_results.csv", index_col=None)
    if res is None:
        st.error("`tree_model_results.csv` not found — run notebook 03.")
        return

    target_tag = st.radio(
        "Target", ["PD", "LGD"], horizontal=True,
        format_func=lambda t: f"{t} — {'Default_Probability' if t=='PD' else 'Loss_Given_Default'}",
    )
    sub = res[res["Target"] == target_tag].copy()

    best = sub.sort_values("Test_RMSE").iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Best model", f"{best['Model']}")
    c2.metric("Feature set", best["Features"])
    c3.metric("Test RMSE", f"{best['Test_RMSE']:.4f}")
    c4.metric("Test R²", f"{best['Test_R2']:.3f}")

    st.divider()
    st.subheader("All configurations")
    show = sub[
        ["Model", "Features", "n_features", "CV_RMSE_mean", "CV_RMSE_sd",
         "Test_RMSE", "Test_MAE", "Test_R2"]
    ].rename(
        columns={
            "n_features": "n feat", "CV_RMSE_mean": "CV RMSE", "CV_RMSE_sd": "CV sd",
            "Test_RMSE": "Test RMSE", "Test_MAE": "Test MAE", "Test_R2": "Test R²",
        }
    )
    st.dataframe(show.round(4), hide_index=True, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(
            sub, x="Model", y="Test_RMSE", color="Features", barmode="group",
            color_discrete_sequence=[ACCENT2, "#55A868"],
            title="Test RMSE (lower is better)",
        )
        fig.update_layout(height=360, margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(
            sub, x="Model", y="Test_R2", color="Features", barmode="group",
            color_discrete_sequence=[ACCENT2, "#55A868"],
            title="Test R² (higher is better)",
        )
        fig.update_layout(height=360, margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Predicted vs actual on the held-out test set")
    target = PD_COL if target_tag == "PD" else LGD_COL
    model_name = st.selectbox("Model", ["XGBoost", "RandomForest"])
    bundle = get_model(model_name, target, "selected")
    _, X_te, _, y_te = get_test_frame(target)
    pred = bundle["model"].predict(X_te[bundle["features"]])

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(x=y_te, y=pred, mode="markers",
                   marker=dict(size=6, opacity=0.55, color=ACCENT2), name="test loans")
    )
    lo, hi = float(min(y_te.min(), pred.min())), float(max(y_te.max(), pred.max()))
    fig.add_trace(
        go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines",
                   line=dict(dash="dash", color="black"), name="perfect prediction")
    )
    fig.update_layout(
        height=460, margin=dict(l=10, r=10, t=30, b=10),
        xaxis_title=f"actual {target}", yaxis_title="predicted",
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Tuned hyperparameters"):
        for _, row in sub.iterrows():
            st.markdown(f"**{row['Model']} · {row['Features']} features**")
            st.json(json.loads(row["best_params"]))


# ---------------------------------------------------------------------------
# Page: Risk Calculator
# ---------------------------------------------------------------------------

def page_calculator() -> None:
    st.title("Risk Calculator")
    caption(
        "Price a single loan. Adjust the drivers the models actually use, and "
        "the PD and LGD models score it live. Expected Loss combines them with "
        "your exposure assumption."
    )

    df = get_raw()
    sel = get_selected()["features"]
    model_name = st.sidebar.selectbox("Scoring model", ["XGBoost", "RandomForest"])

    pd_bundle = get_model(model_name, PD_COL, "selected")
    lgd_bundle = get_model(model_name, LGD_COL, "selected")

    st.subheader("Borrower profile")
    preset = st.radio(
        "Start from",
        ["Dataset median", "Random borrower from the data"],
        horizontal=True,
    )
    if preset == "Random borrower from the data":
        if "row_idx" not in st.session_state:
            st.session_state.row_idx = int(np.random.randint(len(df)))
        if st.button("Draw another borrower"):
            st.session_state.row_idx = int(np.random.randint(len(df)))
        base = df.iloc[st.session_state.row_idx]
        st.caption(f"Showing borrower #{st.session_state.row_idx} from the dataset.")
    else:
        base = df[ALL_FEATURES].median()

    values: dict[str, float] = {}
    tab_pd, tab_lgd = st.tabs(
        [f"PD drivers ({len(sel[PD_COL])})", f"LGD drivers ({len(sel[LGD_COL])})"]
    )

    def controls(container, feats, key_prefix):
        with container:
            cols = container.columns(2)
            for i, f in enumerate(feats):
                with cols[i % 2]:
                    if f in BINARY_FEATURES:
                        values[f] = float(
                            st.selectbox(
                                f, [0, 1], index=int(base[f]), key=f"{key_prefix}_{f}"
                            )
                        )
                    else:
                        lo, hi = float(df[f].min()), float(df[f].max())
                        values[f] = float(
                            st.slider(
                                f, lo, hi, float(base[f]),
                                step=(hi - lo) / 200, key=f"{key_prefix}_{f}",
                            )
                        )

    controls(tab_pd, sel[PD_COL], "pd")
    controls(tab_lgd, sel[LGD_COL], "lgd")

    row = pd.Series(base[ALL_FEATURES], index=ALL_FEATURES).astype(float)
    for k, v in values.items():
        row[k] = v
    frame = row.to_frame().T

    pd_hat = float(np.clip(pd_bundle["model"].predict(frame[pd_bundle["features"]])[0], 0, 1))
    lgd_hat = float(np.clip(lgd_bundle["model"].predict(frame[lgd_bundle["features"]])[0], 0, 1))

    st.divider()
    st.subheader("Exposure")
    ead = st.number_input(
        "Exposure at Default (EAD)", min_value=1_000.0, max_value=10_000_000.0,
        value=float(DEFAULT_EAD), step=5_000.0,
        help="Not present in the dataset — supply the loan's outstanding exposure.",
    )
    el = pd_hat * lgd_hat * ead

    st.subheader("Result")
    c1, c2, c3 = st.columns(3)
    c1.metric("Probability of Default", f"{pd_hat:.1%}",
              delta=f"{pd_hat - df[PD_COL].mean():+.1%} vs portfolio")
    c2.metric("Loss Given Default", f"{lgd_hat:.1%}",
              delta=f"{lgd_hat - df[LGD_COL].mean():+.1%} vs portfolio")
    c3.metric("Expected Loss", f"${el:,.0f}", delta=f"{el/ead:.2%} of exposure")

    st.latex(
        rf"EL = {pd_hat:.4f} \times {lgd_hat:.4f} \times \${ead:,.0f} = \${el:,.0f}"
    )

    pct = float((df[PD_COL] < pd_hat).mean())
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=df[PD_COL], nbinsx=45, marker_color="#d9d9d9", name="portfolio"))
    fig.add_vline(x=pd_hat, line_color=ACCENT, line_width=3,
                  annotation_text=f"this loan — {pct:.0%} percentile")
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10),
                      title="Where this borrower sits in the portfolio's PD distribution",
                      showlegend=False, bargap=0.03)
    st.plotly_chart(fig, use_container_width=True)

    if pd_hat > df[PD_COL].quantile(0.90):
        st.error("**High risk** — PD is in the portfolio's worst decile.")
    elif pd_hat < df[PD_COL].quantile(0.25):
        st.success("**Low risk** — PD is in the portfolio's best quartile.")
    else:
        st.info("**Moderate risk** — PD sits in the middle of the portfolio.")

    st.caption(
        "Features outside the selected driver sets are held at the chosen "
        "profile's values. Since the models consume only the selected features, "
        "they have no effect on the prediction."
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

ROUTES = {
    "Overview": page_overview,
    "Data Explorer": page_data,
    "Feature Selection": page_selection,
    "Model Performance": page_performance,
    "Risk Calculator": page_calculator,
}

try:
    ROUTES[page]()
except FileNotFoundError as exc:
    st.error(f"Missing artifact: {exc}")
    st.caption("Run the notebooks in order to regenerate the artifacts.")
