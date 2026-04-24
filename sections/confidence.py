"""Confidence interval calculators."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from utils import clean_movies, numeric_columns, pretty_label


def render() -> None:
    st.title("📏 Confidence Intervals")
    st.caption("How precise are our estimates of movie-population parameters?")

    df = clean_movies()

    tab_mean, tab_prop, tab_groups = st.tabs(
        ["Mean (numeric variable)", "Proportion (profitable movies)", "Compare groups"]
    )

    # ----- Mean CI -----
    with tab_mean:
        col1, col2, col3 = st.columns(3)
        var = col1.selectbox("Variable", numeric_columns(), index=1, format_func=pretty_label)
        conf = col2.slider("Confidence level", 0.80, 0.99, 0.95, step=0.01)
        method = col3.radio("Method", ["t-interval", "Bootstrap"], horizontal=True)

        series = df[var].dropna()
        mean = series.mean()
        se = series.std(ddof=1) / np.sqrt(len(series))

        if method == "t-interval":
            t_crit = stats.t.ppf((1 + conf) / 2, df=len(series) - 1)
            lo, hi = mean - t_crit * se, mean + t_crit * se
        else:
            rng = np.random.default_rng(7)
            boots = np.array([rng.choice(series, size=len(series), replace=True).mean()
                              for _ in range(2000)])
            lo, hi = np.quantile(boots, [(1-conf)/2, 1-(1-conf)/2])

        c1, c2, c3 = st.columns(3)
        c1.metric(f"Point estimate (mean)", f"{mean:,.2f}")
        c2.metric(f"{int(conf*100)}% CI lower", f"{lo:,.2f}")
        c3.metric(f"{int(conf*100)}% CI upper", f"{hi:,.2f}")

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=[lo, hi], y=[0, 0], mode="lines",
                                 line=dict(width=6, color="#1f77b4"), name="CI"))
        fig.add_trace(go.Scatter(x=[mean], y=[0], mode="markers",
                                 marker=dict(size=14, color="#d62728"), name="mean"))
        fig.update_layout(
            xaxis_title=pretty_label(var),
            yaxis=dict(visible=False),
            height=180,
            margin=dict(l=40, r=40, t=40, b=40),
            title=f"{int(conf*100)}% confidence interval for the mean",
        )
        st.plotly_chart(fig, use_container_width=True)

        st.info(
            f"We are **{int(conf*100)}% confident** that the true mean {pretty_label(var).lower()} "
            f"across all TMDB-quality movies lies between **{lo:,.2f}** and **{hi:,.2f}**. "
            "Wider intervals = less precision; they shrink as the sample grows."
        )

    # ----- Proportion CI -----
    with tab_prop:
        st.subheader("What share of movies are profitable?")
        prop = df["profitable"].mean()
        k = int(df["profitable"].sum())
        n = len(df)
        conf = st.slider("Confidence level", 0.80, 0.99, 0.95, step=0.01, key="prop_conf")
        z = stats.norm.ppf((1 + conf) / 2)
        se_p = np.sqrt(prop * (1 - prop) / n)
        lo, hi = prop - z * se_p, prop + z * se_p

        c1, c2, c3 = st.columns(3)
        c1.metric("Profitable movies", f"{k:,} / {n:,}")
        c2.metric("Sample proportion p̂", f"{prop:.1%}")
        c3.metric(f"{int(conf*100)}% CI", f"{lo:.1%} – {hi:.1%}")

        st.info(
            f"Among cleaned TMDB films, **{prop:.1%}** were profitable. "
            f"With {int(conf*100)}% confidence, the true population share of profitable movies "
            f"lies between **{lo:.1%}** and **{hi:.1%}**."
        )

    # ----- Compare groups -----
    with tab_groups:
        st.subheader("Compare mean revenue across groups with error bars")
        group_var = st.selectbox("Group by", ["primary_genre", "budget_tier", "decade"])
        conf = st.slider("Confidence level", 0.80, 0.99, 0.95, step=0.01, key="grp_conf")

        stats_tbl = []
        for g, sub in df.groupby(group_var):
            s = sub["revenue"].dropna()
            if len(s) < 5:
                continue
            m = s.mean()
            se = s.std(ddof=1) / np.sqrt(len(s))
            t_crit = stats.t.ppf((1 + conf) / 2, df=len(s) - 1)
            stats_tbl.append({"group": str(g), "n": len(s), "mean": m,
                              "lo": m - t_crit * se, "hi": m + t_crit * se})
        tbl = pd.DataFrame(stats_tbl).sort_values("mean", ascending=False).head(15)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=tbl["mean"], y=tbl["group"], mode="markers",
            marker=dict(size=10, color="#1f77b4"),
            error_x=dict(type="data", symmetric=False,
                         array=tbl["hi"] - tbl["mean"],
                         arrayminus=tbl["mean"] - tbl["lo"]),
            name="Mean revenue",
        ))
        fig.update_layout(
            title=f"Mean revenue by {group_var} with {int(conf*100)}% confidence intervals",
            xaxis_title="Mean revenue (USD)",
            yaxis=dict(autorange="reversed"),
            height=550,
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            "Groups whose CIs **do not overlap** plausibly have different true means. "
            "Overlap does not automatically mean the groups are equal — for a formal "
            "comparison, use the **Hypothesis Testing** section."
        )
