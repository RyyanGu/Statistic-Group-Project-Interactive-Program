"""Descriptive statistics section."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

from utils import clean_movies, numeric_columns, pretty_label


def _summary_stats(series: pd.Series) -> dict:
    clean = series.dropna()
    return {
        "Count": int(clean.shape[0]),
        "Mean": float(clean.mean()),
        "Median": float(clean.median()),
        "Mode": float(clean.mode().iloc[0]) if not clean.mode().empty else np.nan,
        "Std. deviation": float(clean.std()),
        "Variance": float(clean.var()),
        "Minimum": float(clean.min()),
        "25th percentile (Q1)": float(clean.quantile(0.25)),
        "75th percentile (Q3)": float(clean.quantile(0.75)),
        "Maximum": float(clean.max()),
        "IQR": float(clean.quantile(0.75) - clean.quantile(0.25)),
        "Skewness": float(stats.skew(clean)),
        "Kurtosis (excess)": float(stats.kurtosis(clean)),
    }


def render() -> None:
    st.title("📊 Descriptive Statistics")
    st.caption("Summaries of center, spread, and shape for any numeric variable.")

    df = clean_movies()

    with st.container():
        col_a, col_b = st.columns([2, 1])
        variable = col_a.selectbox(
            "Choose a variable",
            numeric_columns(),
            format_func=pretty_label,
        )
        group_by_genre = col_b.toggle("Break out by genre", value=False)

    series = df[variable]
    stats_dict = _summary_stats(series)

    st.subheader(f"Summary of {pretty_label(variable)}")

    cards = st.columns(4)
    order = ["Count", "Mean", "Median", "Std. deviation",
             "Minimum", "25th percentile (Q1)", "75th percentile (Q3)", "Maximum"]
    for i, key in enumerate(order):
        value = stats_dict[key]
        fmt = f"{value:,.0f}" if abs(value) >= 1000 else f"{value:,.2f}"
        cards[i % 4].metric(key, fmt)

    st.markdown("**Shape of the distribution**")
    shape = st.columns(3)
    shape[0].metric("IQR", f"{stats_dict['IQR']:,.2f}")
    shape[1].metric("Skewness", f"{stats_dict['Skewness']:.2f}",
                    help="Positive = long right tail, negative = long left tail, 0 = symmetric.")
    shape[2].metric("Excess kurtosis", f"{stats_dict['Kurtosis (excess)']:.2f}",
                    help="Positive = heavier tails than a normal distribution.")

    # Histogram with mean/median reference lines
    fig = px.histogram(df, x=variable, nbins=40, opacity=0.85,
                       labels={variable: pretty_label(variable)})
    fig.add_vline(x=stats_dict["Mean"], line_dash="dash", line_color="#d62728",
                  annotation_text="Mean", annotation_position="top")
    fig.add_vline(x=stats_dict["Median"], line_dash="dot", line_color="#2ca02c",
                  annotation_text="Median", annotation_position="top")
    fig.update_layout(height=420, bargap=0.05)
    st.plotly_chart(fig, use_container_width=True)

    if stats_dict["Skewness"] > 1:
        st.info(
            f"**Right-skewed:** the mean (${stats_dict['Mean']:,.0f}) is pulled up by a small number "
            f"of blockbusters. The median (${stats_dict['Median']:,.0f}) is a better 'typical' value."
        )
    elif stats_dict["Skewness"] < -1:
        st.info("**Left-skewed:** most values are high, with a long tail of lower values.")

    if group_by_genre:
        st.subheader(f"{pretty_label(variable)} by primary genre")
        by_genre = (
            df.groupby("primary_genre")[variable]
            .agg(["count", "mean", "median", "std"])
            .sort_values("mean", ascending=False)
            .rename(columns={"count": "N", "mean": "Mean", "median": "Median", "std": "Std"})
        )
        st.dataframe(by_genre.style.format({"Mean": "{:,.2f}", "Median": "{:,.2f}", "Std": "{:,.2f}"}),
                     use_container_width=True)

        fig_box = px.box(df, x="primary_genre", y=variable,
                         labels={variable: pretty_label(variable), "primary_genre": "Primary genre"})
        fig_box.update_layout(height=450, xaxis_tickangle=-30)
        st.plotly_chart(fig_box, use_container_width=True)

    with st.expander("What do these numbers mean?"):
        st.markdown(
            """
            * **Mean** — arithmetic average; sensitive to outliers (blockbusters).
            * **Median** — the middle value; robust to extreme values.
            * **Standard deviation** — typical distance of observations from the mean.
            * **Quartiles / IQR** — how spread out the middle 50% of movies are.
            * **Skewness** — asymmetry. Revenue is strongly right-skewed: a few mega-hits
              pull the mean well above the median.
            * **Kurtosis** — tail heaviness. High positive values mean extreme outliers
              are more common than a normal bell curve would predict.
            """
        )
