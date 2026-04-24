"""Sampling methods + Central Limit Theorem demonstration."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import clean_movies, numeric_columns, pretty_label


def render() -> None:
    st.title("🎲 Sampling & the Central Limit Theorem")
    st.caption(
        "Why can a small sample tell us something about the whole population? "
        "This section shows three sampling methods and demonstrates the CLT live."
    )

    df = clean_movies()

    tab_methods, tab_clt = st.tabs(["Sampling methods", "Central Limit Theorem"])

    # ----- Sampling methods -----
    with tab_methods:
        st.subheader("Draw a sample from the TMDB population")
        col1, col2, col3 = st.columns(3)
        method = col1.radio("Method", ["Simple random", "Systematic", "Stratified (by genre)"])
        n = col2.slider("Sample size", 20, 500, 100, step=10)
        seed = col3.number_input("Random seed", value=42, step=1)

        rng = np.random.default_rng(int(seed))
        if method == "Simple random":
            sample = df.sample(n=n, random_state=int(seed))
        elif method == "Systematic":
            step = max(1, len(df) // n)
            start = int(rng.integers(0, step))
            sample = df.iloc[start::step].head(n).copy()
        else:
            # Proportional allocation
            props = df["primary_genre"].value_counts(normalize=True)
            parts = []
            remaining = n
            for genre, p in props.items():
                take = int(round(p * n))
                sub = df[df["primary_genre"] == genre]
                take = min(take, len(sub), remaining)
                if take > 0:
                    parts.append(sub.sample(n=take, random_state=int(seed)))
                    remaining -= take
            sample = pd.concat(parts).head(n)

        pop_mean = df["revenue"].mean()
        sample_mean = sample["revenue"].mean()

        c1, c2, c3 = st.columns(3)
        c1.metric("Population mean revenue", f"${pop_mean:,.0f}")
        c2.metric("Sample mean revenue", f"${sample_mean:,.0f}",
                  delta=f"{(sample_mean - pop_mean) / pop_mean * 100:+.1f}% vs population")
        c3.metric("Sample size", f"{len(sample):,}")

        fig = px.histogram(sample, x="revenue", nbins=30,
                           title="Revenue distribution in the drawn sample")
        fig.add_vline(x=sample_mean, line_dash="dash", line_color="#d62728",
                      annotation_text="Sample mean", annotation_position="top")
        fig.add_vline(x=pop_mean, line_dash="dot", line_color="#2ca02c",
                      annotation_text="Population mean", annotation_position="top")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            """
            * **Simple random** — every movie equally likely. Easiest and unbiased.
            * **Systematic** — pick every *k*-th movie after a random start. Quick when
              the data is already in random order, but dangerous if there's a pattern.
            * **Stratified** — split the population into strata (we use primary genre)
              and sample from each proportionally. Guarantees every genre appears,
              which reduces the variance of estimates that depend on genre mix.
            """
        )

    # ----- CLT demo -----
    with tab_clt:
        st.subheader("Watch the sampling distribution become bell-shaped")
        st.markdown(
            "We draw many random samples, compute each sample's mean, and plot the "
            "distribution of those means. The CLT says this distribution will look "
            "approximately **normal** as the sample size grows — even though movie "
            "revenue itself is heavily right-skewed."
        )

        col1, col2, col3 = st.columns(3)
        variable = col1.selectbox("Variable", numeric_columns(), index=1, format_func=pretty_label)
        n = col2.slider("Sample size (n)", 5, 300, 40, step=5)
        n_samples = col3.slider("Number of samples", 100, 5000, 1500, step=100)

        population = df[variable].dropna().values
        rng = np.random.default_rng(123)
        means = np.array([rng.choice(population, size=n, replace=True).mean()
                          for _ in range(n_samples)])

        pop_mean = population.mean()
        pop_std = population.std(ddof=1)
        se = pop_std / np.sqrt(n)

        c1, c2, c3 = st.columns(3)
        c1.metric("Population mean μ", f"{pop_mean:,.2f}")
        c2.metric("Mean of sample means", f"{means.mean():,.2f}")
        c3.metric("Std. of sample means (SE)",
                  f"{means.std(ddof=1):,.2f}",
                  help=f"Theory predicts σ/√n ≈ {se:,.2f}.")

        col_a, col_b = st.columns(2)
        fig_pop = px.histogram(pd.DataFrame({variable: population}), x=variable,
                               nbins=50, title=f"Population distribution of {pretty_label(variable)}")
        col_a.plotly_chart(fig_pop, use_container_width=True)

        fig_mean = px.histogram(pd.DataFrame({"mean": means}), x="mean", nbins=40,
                                title=f"Distribution of {n_samples} sample means (n={n})")
        fig_mean.add_vline(x=pop_mean, line_dash="dash", line_color="#d62728",
                           annotation_text="True μ", annotation_position="top")
        col_b.plotly_chart(fig_mean, use_container_width=True)

        st.success(
            f"Even though the population is skewed, the distribution of sample means "
            f"is roughly bell-shaped and centered on the true mean — that's the CLT in action. "
            f"Standard error shrinks like 1/√n, so doubling n only cuts uncertainty by ~30%."
        )
