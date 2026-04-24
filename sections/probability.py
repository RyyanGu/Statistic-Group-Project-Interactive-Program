"""Empirical probability and conditional probability explorer."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import clean_movies, format_currency


def render() -> None:
    st.title("🎯 Probability Concepts")
    st.caption(
        "We treat the ~3,200 cleaned films as our population and compute "
        "**empirical probabilities** — the proportion of films satisfying each condition."
    )

    df = clean_movies()
    n = len(df)

    tab_marginal, tab_conditional, tab_bayes = st.tabs(
        ["Event probability", "Conditional probability", "Bayes-style reasoning"]
    )

    # ----- Marginal -----
    with tab_marginal:
        st.subheader("What is the probability that a random movie…?")
        col1, col2 = st.columns(2)

        metric = col1.selectbox("Variable",
                                ["revenue", "budget", "vote_average", "popularity", "runtime"],
                                format_func=lambda x: x.replace("_", " ").title())
        threshold_kind = col2.radio("Condition", [">", "<", "between"], horizontal=True)

        series = df[metric]
        if threshold_kind == "between":
            lo, hi = st.slider(
                f"{metric} range",
                float(series.min()), float(series.max()),
                (float(series.quantile(0.25)), float(series.quantile(0.75))),
            )
            event = (series >= lo) & (series <= hi)
            label = f"{metric} between {lo:,.0f} and {hi:,.0f}"
        else:
            value = st.slider(
                f"Threshold for {metric}",
                float(series.min()), float(series.max()), float(series.median()),
            )
            event = series > value if threshold_kind == ">" else series < value
            label = f"{metric} {threshold_kind} {value:,.0f}"

        p = event.mean()
        c1, c2, c3 = st.columns(3)
        c1.metric("P(event)", f"{p:.1%}")
        c2.metric("Matching movies", f"{int(event.sum()):,}")
        c3.metric("Total movies", f"{n:,}")

        st.caption(f"Event: **{label}**")

        fig = px.histogram(df, x=metric, nbins=50, opacity=0.6,
                           color=event.map({True: "In event", False: "Not in event"}),
                           color_discrete_map={"In event": "#d62728", "Not in event": "#1f77b4"},
                           title=f"Where the event falls on the {metric} distribution")
        st.plotly_chart(fig, use_container_width=True)

    # ----- Conditional -----
    with tab_conditional:
        st.subheader("P(high revenue | high budget) and other conditionals")
        st.markdown(
            "We split both variables into **low / mid / high** tiers (by thirds) "
            "and compute the joint and conditional probabilities."
        )

        joint = pd.crosstab(df["budget_tier"], df["revenue_tier"])
        joint_prob = joint / joint.values.sum()

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Joint probabilities P(budget tier, revenue tier)**")
            st.dataframe(joint_prob.style.format("{:.1%}").background_gradient(cmap="Blues"),
                         use_container_width=True)
        with col2:
            row_cond = joint.div(joint.sum(axis=1), axis=0)
            st.markdown("**P(revenue tier | budget tier)**")
            st.dataframe(row_cond.style.format("{:.1%}").background_gradient(cmap="Oranges"),
                         use_container_width=True)

        p_hi_rev_given_hi_bud = row_cond.loc["High budget", "High revenue"]
        p_hi_rev = (df["revenue_tier"] == "High revenue").mean()
        lift = p_hi_rev_given_hi_bud / p_hi_rev

        st.info(
            f"**P(high revenue | high budget) = {p_hi_rev_given_hi_bud:.1%}**, "
            f"versus the unconditional **P(high revenue) = {p_hi_rev:.1%}**. "
            f"High-budget films are **{lift:.1f}×** more likely to end up in the top revenue tier "
            "— that's our first quantitative piece of evidence that budget matters."
        )

    # ----- Bayes -----
    with tab_bayes:
        st.subheader("A Bayes-style question")
        st.markdown(
            """
            Suppose a movie is highly rated (vote_average ≥ 7). How likely is it to be a
            top-revenue film? We compute every ingredient directly from the data.
            """
        )

        high_rated = df["vote_average"] >= 7
        top_rev = df["revenue_tier"] == "High revenue"

        p_h = high_rated.mean()
        p_t = top_rev.mean()
        p_h_given_t = high_rated[top_rev].mean()
        p_t_given_h = top_rev[high_rated].mean()

        rows = [
            ("P(highly rated)", p_h),
            ("P(top-revenue tier)", p_t),
            ("P(highly rated | top-revenue)", p_h_given_t),
            ("P(top-revenue | highly rated)", p_t_given_h),
        ]
        st.dataframe(
            pd.DataFrame(rows, columns=["Quantity", "Probability"])
              .assign(Probability=lambda d: d["Probability"].map("{:.1%}".format)),
            hide_index=True, use_container_width=True,
        )

        st.markdown(
            f"""
            Notice that P(top-revenue | highly rated) = **{p_t_given_h:.1%}**,
            which can also be derived from Bayes' rule:

            $$
            P(\\text{{top}} \\mid \\text{{rated}}) =
            \\frac{{P(\\text{{rated}} \\mid \\text{{top}}) \\cdot P(\\text{{top}})}}{{P(\\text{{rated}})}}
            = \\frac{{{p_h_given_t:.3f} \\times {p_t:.3f}}}{{{p_h:.3f}}}
            \\approx {(p_h_given_t*p_t/p_h):.1%}
            $$

            A high rating raises the odds of being a top-revenue film, but doesn't guarantee it —
            many great reviews do not translate into box-office blockbusters.
            """
        )
