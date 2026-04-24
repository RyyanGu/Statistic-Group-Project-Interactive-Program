"""Executive summary, takeaways, glossary, and references."""

import streamlit as st

from utils import clean_movies, format_currency


def render() -> None:
    st.title("📘 Glossary & Takeaways")

    df = clean_movies()

    st.subheader("Executive summary")
    st.markdown(
        f"""
        Across **{len(df):,}** cleaned TMDB films from
        {int(df['release_year'].min())}–{int(df['release_year'].max())}, the
        data tell a consistent story:

        1. **Revenue is extremely right-skewed.** A handful of blockbusters
           earn far more than the typical film (mean ≫ median).
        2. **Budget is the single strongest linear predictor of revenue.**
           High-budget films are several times more likely to land in the
           top revenue tier, and the t-test confirms the gap is not chance.
        3. **Popularity and vote_count** also matter — they proxy for audience
           attention and marketing reach.
        4. **Runtime and rating** have much weaker ties to revenue. Critical
           acclaim is not the same thing as box-office success.
        5. **Genre matters, but not as much as money.** Action and Adventure
           films average higher revenue, but the chi-square test shows only
           modest differences in profitability rates.
        6. Our multiple regression (log-revenue on budget, popularity,
           vote_average, vote_count, runtime, release year, num_genres)
           explains roughly **half** of the variation in log-revenue — a
           strong fit for real-world box-office data.
        """
    )

    st.subheader("Statistical glossary")
    st.markdown(
        """
        | Term | Plain-English meaning |
        |---|---|
        | **Population** | All movies we're trying to say something about. |
        | **Sample** | A subset of the population we actually measure. |
        | **Mean / Median** | Average / middle value of a variable. |
        | **Standard deviation** | Typical distance of a value from the mean. |
        | **Skewness** | How asymmetric the distribution is. |
        | **Correlation (r)** | Strength and direction of a linear relationship (−1 to 1). |
        | **Probability** | Long-run share of times an event would occur. |
        | **Conditional probability** | Probability of A given that B happened. |
        | **Sampling distribution** | Distribution of a statistic across many samples. |
        | **Central Limit Theorem** | Sample means become normally distributed as n grows. |
        | **Confidence interval** | Range that plausibly contains the true value. |
        | **Hypothesis test** | A decision rule to see if data support a claim. |
        | **p-value** | Probability of a result this extreme if H₀ were true. |
        | **Regression** | A line (or surface) that predicts Y from one or more Xs. |
        | **R²** | Share of variation in Y explained by the regression. |
        """
    )

    st.subheader("Why the findings matter")
    st.markdown(
        """
        For studios, the analysis reinforces that **box-office revenue is
        mostly a function of scale** — production budget and marketed
        popularity — rather than craft quality (rating). But the low R²
        contribution of individual factors also shows that **luck and
        unobserved factors** (stars, franchise, timing, competing releases)
        still drive a large share of outcomes. Statistical reasoning lets
        us separate the reliable patterns from noise instead of telling
        stories about single hits.
        """
    )

    st.subheader("Data source")
    st.markdown(
        """
        * **TMDB 5000 Movies Dataset** — released on Kaggle, scraped from
          [The Movie Database](https://www.themoviedb.org) API.
        * 4,803 films with budget, revenue, runtime, rating, popularity,
          genres, and more. We use a cleaned subset with valid budget and
          revenue.
        """
    )

    st.subheader("Group collaboration template")
    st.markdown(
        """
        | Member | Suggested role |
        |---|---|
        | 1 | Question framing, overview slide, dataset description |
        | 2 | Descriptive statistics + data visualization |
        | 3 | Sampling + probability + confidence intervals |
        | 4 | Hypothesis testing + regression |
        | 5 | Interpretation, takeaways, presentation design |

        Edit `sections/glossary.py` and `sections/overview.py` to insert your
        real group members' names before the presentation.
        """
    )
