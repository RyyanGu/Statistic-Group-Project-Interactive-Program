"""Landing page: project motivation, dataset description."""

import streamlit as st

from utils import clean_movies, format_currency, load_movies


def render() -> None:
    st.title("🎬 What Drives a Movie's Revenue?")
    st.caption("A statistics project on the TMDB 5000 Movies dataset.")

    st.markdown(
        """
        Movies are a huge business — but why do some films earn billions while
        others flop? This project uses the **TMDB 5000 Movies** dataset to
        investigate which factors (budget, popularity, runtime, genre, ratings)
        are most strongly associated with box-office revenue.

        We apply the full statistical toolkit from the course:
        descriptive statistics, visualization, sampling, probability,
        confidence intervals, hypothesis testing, and regression.
        """
    )

    raw = load_movies()
    clean = clean_movies()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Movies in raw file", f"{len(raw):,}")
    c2.metric("Movies after cleaning", f"{len(clean):,}")
    c3.metric("Total revenue", format_currency(clean["revenue"].sum()))
    c4.metric("Year range", f"{int(clean['release_year'].min())}–{int(clean['release_year'].max())}")

    st.subheader("Why this question matters")
    st.markdown(
        """
        * **Studios** commit hundreds of millions per film and want to allocate
          budget to the factors that actually pay off.
        * **Investors and distributors** price risk based on revenue forecasts.
        * **Audiences and journalists** care about what makes a hit.

        Our analysis turns a simple question — *"what predicts revenue?"* —
        into a tour of the statistical tools that power real business decisions.
        """
    )

    st.subheader("Dataset at a glance")
    st.markdown(
        """
        The dataset comes from **The Movie Database (TMDB)** and is published
        on Kaggle. It contains one row per film with metadata such as budget,
        revenue, release date, runtime, genres, rating, and popularity.

        For the analyses that follow we keep only movies that were:

        1. **Released** (not in production),
        2. have **budget > \\$1,000 and revenue > \\$1,000** (TMDB uses 0 as a
           missing-data marker for money columns),
        3. have a valid runtime and release date.

        That leaves a clean panel of about **3,200 films** from 1916–2017.
        """
    )

    st.subheader("Variable glossary")
    st.dataframe(
        {
            "Variable": ["budget", "revenue", "profit", "roi", "runtime",
                         "vote_average", "vote_count", "popularity",
                         "primary_genre", "release_year"],
            "Meaning": [
                "Production budget, in US dollars.",
                "Worldwide box-office revenue, in US dollars.",
                "revenue − budget (derived).",
                "profit ÷ budget (derived — return on investment).",
                "Length of the film in minutes.",
                "TMDB user rating, 0–10.",
                "Number of TMDB users who rated the film.",
                "TMDB popularity score (views, searches, interactions).",
                "First genre listed for the film.",
                "Year the movie was released.",
            ],
        },
        hide_index=True,
        use_container_width=True,
    )

    with st.expander("Preview the cleaned data"):
        st.dataframe(
            clean[["title", "release_year", "primary_genre", "budget",
                   "revenue", "profit", "runtime", "vote_average", "popularity"]]
            .sort_values("revenue", ascending=False)
            .head(25),
            use_container_width=True,
            hide_index=True,
        )

    st.info(
        "Use the sidebar to walk through each statistical section. "
        "Each one is interactive — pick variables and see how the answers change."
    )
