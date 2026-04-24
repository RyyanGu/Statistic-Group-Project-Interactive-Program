"""What Drives Movie Revenue? — An interactive statistics project on TMDB 5000.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from sections import (
    overview,
    descriptive,
    visualize,
    sampling,
    probability,
    confidence,
    hypothesis,
    regression,
    explorer,
    glossary,
)

st.set_page_config(
    page_title="What Drives Movie Revenue?",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

SECTIONS = {
    "🏠 Project Overview": overview.render,
    "📊 Descriptive Statistics": descriptive.render,
    "📈 Data Visualization": visualize.render,
    "🎲 Sampling & CLT": sampling.render,
    "🎯 Probability": probability.render,
    "📏 Confidence Intervals": confidence.render,
    "🧪 Hypothesis Testing": hypothesis.render,
    "📉 Regression": regression.render,
    "🔍 Interactive Explorer": explorer.render,
    "📘 Glossary & Takeaways": glossary.render,
}


def main() -> None:
    st.sidebar.title("🎬 Movie Revenue Project")
    st.sidebar.caption(
        "Statistics for Business & Economics — Group Project (Option 2).\n\n"
        "Use the menu below to walk through the analysis."
    )

    choice = st.sidebar.radio("Sections", list(SECTIONS.keys()), label_visibility="collapsed")

    st.sidebar.divider()
    st.sidebar.markdown("**Dataset:** TMDB 5000 Movies (Kaggle)")
    st.sidebar.markdown("**Question:** What factors drive a movie's box-office revenue?")
    st.sidebar.markdown(
        "**Methods used:** descriptive stats · visualization · sampling · "
        "probability · confidence intervals · hypothesis tests · regression"
    )

    SECTIONS[choice]()


if __name__ == "__main__":
    main()
