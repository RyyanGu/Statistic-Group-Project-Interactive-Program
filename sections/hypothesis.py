"""Hypothesis testing section — t-tests, chi-square, correlation tests."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

from utils import clean_movies, numeric_columns, pretty_label


def _p_verdict(p: float, alpha: float) -> str:
    if p < alpha:
        return f"p = {p:.4g} < α = {alpha}. **Reject H₀** — the data provide evidence for H₁."
    return f"p = {p:.4g} ≥ α = {alpha}. **Fail to reject H₀** — not enough evidence against H₀."


def render() -> None:
    st.title("🧪 Hypothesis Testing")
    st.caption("Can we say the patterns we see are real, not just random noise?")

    df = clean_movies()

    test = st.radio(
        "Which test?",
        ["Two-sample t-test (budget tier)",
         "Two-sample t-test (pick two genres)",
         "Chi-square: genre vs. profitability",
         "Correlation test (Pearson r = 0?)"],
        horizontal=False,
    )
    alpha = st.slider("Significance level α", 0.01, 0.10, 0.05, step=0.01)

    # ----- Budget-tier t-test -----
    if test == "Two-sample t-test (budget tier)":
        st.subheader("Do big-budget movies earn more than low-budget ones?")
        st.markdown(
            "**H₀:** mean revenue is the same for high-budget and low-budget films.  \n"
            "**H₁:** mean revenue is higher for high-budget films."
        )
        hi = df.loc[df["budget_tier"] == "High budget", "revenue"].dropna()
        lo = df.loc[df["budget_tier"] == "Low budget", "revenue"].dropna()
        t_stat, p_two = stats.ttest_ind(hi, lo, equal_var=False)
        p_one = p_two / 2 if t_stat > 0 else 1 - p_two / 2

        c1, c2, c3 = st.columns(3)
        c1.metric("Mean revenue — high budget", f"${hi.mean():,.0f}")
        c2.metric("Mean revenue — low budget", f"${lo.mean():,.0f}")
        c3.metric("t statistic", f"{t_stat:.2f}")

        st.info(_p_verdict(p_one, alpha))
        fig = px.box(df[df["budget_tier"].isin(["High budget", "Low budget"])],
                     x="budget_tier", y="revenue", points=False,
                     title="Revenue by budget tier")
        fig.update_yaxes(type="log")
        st.plotly_chart(fig, use_container_width=True)

    # ----- Two-genre t-test -----
    elif test == "Two-sample t-test (pick two genres)":
        st.subheader("Does one genre earn more than another on average?")
        genres = sorted(df["primary_genre"].value_counts().head(15).index)
        col1, col2 = st.columns(2)
        g_a = col1.selectbox("Genre A", genres, index=genres.index("Action") if "Action" in genres else 0)
        g_b = col2.selectbox("Genre B", [g for g in genres if g != g_a],
                             index=(genres.index("Drama") if "Drama" in genres else 1))

        a = df.loc[df["primary_genre"] == g_a, "revenue"].dropna()
        b = df.loc[df["primary_genre"] == g_b, "revenue"].dropna()
        t_stat, p = stats.ttest_ind(a, b, equal_var=False)

        c1, c2, c3 = st.columns(3)
        c1.metric(f"Mean revenue — {g_a}", f"${a.mean():,.0f}", f"n={len(a)}")
        c2.metric(f"Mean revenue — {g_b}", f"${b.mean():,.0f}", f"n={len(b)}")
        c3.metric("t statistic", f"{t_stat:.2f}")

        st.markdown(
            f"**H₀:** mean revenue is the same in {g_a} and {g_b}.  \n"
            f"**H₁:** mean revenue differs between {g_a} and {g_b}."
        )
        st.info(_p_verdict(p, alpha))

        fig = px.box(df[df["primary_genre"].isin([g_a, g_b])],
                     x="primary_genre", y="revenue", points="outliers",
                     title=f"Revenue distribution: {g_a} vs. {g_b}")
        fig.update_yaxes(type="log")
        st.plotly_chart(fig, use_container_width=True)

    # ----- Chi-square -----
    elif test == "Chi-square: genre vs. profitability":
        st.subheader("Is a movie's profitability independent of its genre?")
        st.markdown(
            "**H₀:** profitability and primary genre are independent.  \n"
            "**H₁:** profitability depends on genre."
        )
        top_genres = df["primary_genre"].value_counts().head(10).index
        sub = df[df["primary_genre"].isin(top_genres)].copy()
        table = pd.crosstab(sub["primary_genre"], sub["profitable"])
        table.columns = ["Not profitable", "Profitable"]

        chi2, p, dof, expected = stats.chi2_contingency(table)

        c1, c2, c3 = st.columns(3)
        c1.metric("χ² statistic", f"{chi2:.2f}")
        c2.metric("Degrees of freedom", dof)
        c3.metric("p-value", f"{p:.4g}")

        st.dataframe(table, use_container_width=True)
        st.info(_p_verdict(p, alpha))

        pct = table.div(table.sum(axis=1), axis=0)
        pct["Profitable"] = pct["Profitable"]
        fig = px.bar(pct.reset_index(), x="primary_genre", y="Profitable",
                     labels={"Profitable": "Share profitable", "primary_genre": "Primary genre"},
                     title="Share of films that were profitable, by genre")
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    # ----- Correlation test -----
    else:
        st.subheader("Is there a real linear relationship?")
        col1, col2 = st.columns(2)
        x = col1.selectbox("X", numeric_columns(), index=0, format_func=pretty_label)
        y = col2.selectbox("Y", numeric_columns(), index=1, format_func=pretty_label)

        sub = df[[x, y]].dropna()
        r, p = stats.pearsonr(sub[x], sub[y])

        st.markdown(
            f"**H₀:** there is no linear relationship (ρ = 0) between "
            f"{pretty_label(x)} and {pretty_label(y)}.  \n"
            f"**H₁:** the correlation is non-zero."
        )

        c1, c2, c3 = st.columns(3)
        c1.metric("Pearson r", f"{r:.3f}")
        c2.metric("Sample size", f"{len(sub):,}")
        c3.metric("p-value", f"{p:.4g}")

        st.info(_p_verdict(p, alpha))

        fig = px.scatter(sub, x=x, y=y, opacity=0.5, trendline="ols",
                         labels={x: pretty_label(x), y: pretty_label(y)})
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("How to read hypothesis tests"):
        st.markdown(
            """
            * **Null hypothesis (H₀)** — the "no effect" or "no difference" baseline.
            * **Alternative (H₁)** — what we'd accept if the data are inconsistent with H₀.
            * **p-value** — probability of a result at least as extreme as ours *if H₀ were true*.
            * **α (significance level)** — our tolerance for false positives (commonly 5%).
            * If **p < α**, we say the result is *statistically significant* and reject H₀.
            * Statistical significance does not imply practical importance — always
              check the **effect size** too (the difference in means, the correlation r, etc.).
            """
        )
