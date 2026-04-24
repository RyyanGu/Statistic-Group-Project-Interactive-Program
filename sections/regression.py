"""Linear and multiple regression + predictor tool."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from utils import clean_movies, pretty_label


PREDICTORS = ["budget", "popularity", "vote_average", "vote_count",
              "runtime", "release_year", "num_genres"]


def _fit(df: pd.DataFrame, predictors: list[str], target: str, log_target: bool):
    X = df[predictors].values
    y = np.log10(df[target].values) if log_target else df[target].values
    model = LinearRegression().fit(X, y)
    yhat = model.predict(X)
    r2 = r2_score(y, yhat)
    n, k = X.shape
    adj_r2 = 1 - (1 - r2) * (n - 1) / (n - k - 1)
    residuals = y - yhat
    return model, yhat, residuals, r2, adj_r2


def render() -> None:
    st.title("📉 Regression")
    st.caption(
        "Quantify how each factor contributes to movie revenue, and let a fitted "
        "model predict revenue for any scenario you set."
    )

    df = clean_movies()

    tab_simple, tab_multi, tab_predict = st.tabs(
        ["Simple linear regression", "Multiple regression", "Revenue predictor"]
    )

    # ----- Simple regression -----
    with tab_simple:
        col1, col2, col3 = st.columns(3)
        x = col1.selectbox("Predictor (X)", PREDICTORS, format_func=pretty_label)
        target = col2.selectbox("Outcome (Y)", ["revenue", "profit", "vote_average"],
                                format_func=pretty_label)
        log_y = col3.toggle("Log-transform Y",
                            value=target in {"revenue", "profit"},
                            help="Revenue is very skewed; log10 gives a cleaner linear fit.")

        sub = df[[x, target]].dropna()
        if log_y:
            sub = sub[sub[target] > 0]
        X = sub[[x]].values
        y = np.log10(sub[target].values) if log_y else sub[target].values
        model = LinearRegression().fit(X, y)
        slope = model.coef_[0]
        intercept = model.intercept_
        r2 = r2_score(y, model.predict(X))
        r = np.sign(slope) * np.sqrt(max(r2, 0))

        c1, c2, c3 = st.columns(3)
        c1.metric("Slope (β₁)", f"{slope:.3g}")
        c2.metric("Intercept (β₀)", f"{intercept:.3g}")
        c3.metric("R²", f"{r2:.3f}", help=f"Correlation r ≈ {r:.3f}")

        y_label = f"log10({target})" if log_y else pretty_label(target)
        fig = px.scatter(sub, x=x, y=y, opacity=0.5,
                         labels={x: pretty_label(x), "y": y_label},
                         title=f"Fit: {y_label} = {intercept:.3g} + {slope:.3g}·{x}")
        xs = np.linspace(sub[x].min(), sub[x].max(), 100).reshape(-1, 1)
        fig.add_trace(go.Scatter(x=xs.ravel(), y=model.predict(xs),
                                 mode="lines", name="OLS fit",
                                 line=dict(color="#d62728", width=3)))
        st.plotly_chart(fig, use_container_width=True)

        interpretation = (
            f"**Interpretation.** For every one-unit increase in {pretty_label(x).lower()}, "
            f"{'log-revenue' if log_y else pretty_label(target).lower()} changes by about "
            f"**{slope:.3g}**. The model explains **{r2:.1%}** of the variation in "
            f"{'log-' if log_y else ''}{target}."
        )
        st.info(interpretation)

    # ----- Multiple regression -----
    with tab_multi:
        st.subheader("Use several predictors at once")
        chosen = st.multiselect(
            "Predictors",
            PREDICTORS,
            default=["budget", "popularity", "vote_average", "runtime"],
            format_func=pretty_label,
        )
        log_target = st.toggle("Log-transform revenue", value=True, key="mrlog")

        if not chosen:
            st.warning("Pick at least one predictor.")
            return

        target_col = "revenue"
        sub = df[chosen + [target_col]].dropna()
        if log_target:
            sub = sub[sub[target_col] > 0]
        model, yhat, residuals, r2, adj_r2 = _fit(sub, chosen, target_col, log_target)

        c1, c2, c3 = st.columns(3)
        c1.metric("R²", f"{r2:.3f}")
        c2.metric("Adjusted R²", f"{adj_r2:.3f}")
        c3.metric("N (observations)", f"{len(sub):,}")

        coef_tbl = pd.DataFrame({
            "Predictor": chosen,
            "Coefficient": model.coef_,
            "Mean of predictor": [sub[c].mean() for c in chosen],
        })
        coef_tbl["Contribution at mean"] = coef_tbl["Coefficient"] * coef_tbl["Mean of predictor"]
        st.dataframe(
            coef_tbl.style.format({
                "Coefficient": "{:.3g}",
                "Mean of predictor": "{:,.3g}",
                "Contribution at mean": "{:,.3g}",
            }),
            hide_index=True, use_container_width=True,
        )
        st.caption(f"Model intercept β₀ = {model.intercept_:.3g}")

        y_actual = np.log10(sub[target_col]) if log_target else sub[target_col]
        fig1 = px.scatter(x=yhat, y=y_actual, opacity=0.5,
                          labels={"x": "Predicted", "y": "Actual"},
                          title="Actual vs predicted" + (" (log10)" if log_target else ""))
        mn, mx = min(y_actual.min(), yhat.min()), max(y_actual.max(), yhat.max())
        fig1.add_trace(go.Scatter(x=[mn, mx], y=[mn, mx], mode="lines",
                                  line=dict(color="#d62728", dash="dash"), name="y=x"))
        st.plotly_chart(fig1, use_container_width=True)

        fig2 = px.scatter(x=yhat, y=residuals, opacity=0.5,
                          labels={"x": "Predicted", "y": "Residual"},
                          title="Residuals vs fitted (should look patternless)")
        fig2.add_hline(y=0, line_color="#d62728", line_dash="dash")
        st.plotly_chart(fig2, use_container_width=True)

    # ----- Predictor tool -----
    with tab_predict:
        st.subheader("Predict a movie's revenue")
        st.markdown(
            "Set any combination of inputs; the fitted multiple regression model "
            "(revenue on all PREDICTORS, log-transformed) returns a predicted revenue."
        )

        target_col = "revenue"
        sub = df[PREDICTORS + [target_col]].dropna()
        sub = sub[sub[target_col] > 0]
        model, *_ , r2, adj_r2 = _fit(sub, PREDICTORS, target_col, log_target=True)

        defaults = sub[PREDICTORS].median().to_dict()
        inputs = {}
        cols = st.columns(3)
        for i, p in enumerate(PREDICTORS):
            lo, hi = float(sub[p].quantile(0.01)), float(sub[p].quantile(0.99))
            default = float(defaults[p])
            step = max((hi - lo) / 100, 1e-6)
            inputs[p] = cols[i % 3].slider(pretty_label(p), lo, hi, default, step=step)

        x_vec = np.array([[inputs[p] for p in PREDICTORS]])
        log_pred = float(model.predict(x_vec)[0])
        pred_rev = 10 ** log_pred

        c1, c2, c3 = st.columns(3)
        c1.metric("Predicted revenue", f"${pred_rev:,.0f}")
        c2.metric("log10 revenue", f"{log_pred:.2f}")
        c3.metric("Model adj. R²", f"{adj_r2:.3f}")

        st.caption(
            "The prediction is a point estimate based on the fitted OLS model. "
            "The model is not causal — changing a single input in reality may not "
            "produce the change this model suggests."
        )
