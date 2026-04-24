"""Data visualization section."""

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils import clean_movies, explode_genres, numeric_columns, pretty_label


def render() -> None:
    st.title("📈 Data Visualization")
    st.caption("Figures that reveal the shape of the data and relationships between factors.")

    df = clean_movies()

    tab_dist, tab_genre, tab_time, tab_corr = st.tabs(
        ["Distributions", "By genre", "Over time", "Correlations"]
    )

    # ----- Distributions -----
    with tab_dist:
        col1, col2 = st.columns([2, 1])
        var = col1.selectbox("Variable", numeric_columns(), index=1, format_func=pretty_label)
        log_scale = col2.toggle("Log scale (x-axis)", value=var in {"budget", "revenue", "profit", "vote_count"})

        c1, c2 = st.columns(2)
        fig_hist = px.histogram(df, x=var, nbins=50,
                                labels={var: pretty_label(var)},
                                title=f"Distribution of {pretty_label(var)}")
        if log_scale:
            fig_hist.update_xaxes(type="log")
        c1.plotly_chart(fig_hist, use_container_width=True)

        fig_box = px.box(df, y=var, points="outliers",
                         labels={var: pretty_label(var)},
                         title=f"Box plot of {pretty_label(var)}")
        if log_scale:
            fig_box.update_yaxes(type="log")
        c2.plotly_chart(fig_box, use_container_width=True)

        st.markdown(
            "**Reading the plots.** Histograms show how values are spread across bins. "
            "Box plots mark the median, the middle 50% (box), the whiskers, and outliers — "
            "a compact way to compare spread and skew."
        )

    # ----- By genre -----
    with tab_genre:
        long = explode_genres(df)
        genre_counts = long["genre"].value_counts().reset_index()
        genre_counts.columns = ["genre", "count"]
        top_genres = genre_counts.head(15)

        fig_bar = px.bar(top_genres, x="count", y="genre", orientation="h",
                         title="Most common genres (up to 15)")
        fig_bar.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_bar, use_container_width=True)

        metric = st.selectbox(
            "Average per genre",
            ["revenue", "budget", "profit", "roi", "vote_average", "popularity"],
            format_func=pretty_label,
        )
        agg = (long.groupby("genre")[metric].mean()
                  .reset_index()
                  .sort_values(metric, ascending=False)
                  .head(15))
        fig_genre = px.bar(agg, x="genre", y=metric,
                           labels={metric: f"Average {pretty_label(metric)}"},
                           title=f"Top genres by average {pretty_label(metric).lower()}")
        fig_genre.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig_genre, use_container_width=True)

    # ----- Over time -----
    with tab_time:
        yearly = (df.groupby("release_year")
                    .agg(n=("title", "count"),
                         mean_revenue=("revenue", "mean"),
                         mean_budget=("budget", "mean"),
                         mean_rating=("vote_average", "mean"))
                    .reset_index())
        yearly = yearly[yearly["n"] >= 3]  # drop noisy early years

        metric = st.selectbox(
            "Yearly trend",
            ["mean_revenue", "mean_budget", "mean_rating", "n"],
            format_func=lambda x: {
                "mean_revenue": "Average revenue",
                "mean_budget": "Average budget",
                "mean_rating": "Average rating",
                "n": "Number of movies released",
            }[x],
        )
        fig_year = px.line(yearly, x="release_year", y=metric, markers=True,
                           labels={"release_year": "Release year", metric: metric.replace("_", " ").title()})
        st.plotly_chart(fig_year, use_container_width=True)

        st.markdown(
            "Nominal revenues and budgets rise over time partly because of **inflation** and "
            "**global market expansion**. For cross-era comparisons we usually log-transform or "
            "adjust for inflation."
        )

    # ----- Correlations -----
    with tab_corr:
        cols = ["budget", "revenue", "profit", "runtime", "vote_average",
                "vote_count", "popularity", "num_genres", "release_year"]
        corr = df[cols].corr()
        fig_heat = px.imshow(corr, text_auto=".2f",
                             color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                             aspect="auto",
                             title="Pearson correlation matrix")
        fig_heat.update_layout(height=560)
        st.plotly_chart(fig_heat, use_container_width=True)

        col1, col2 = st.columns(2)
        x = col1.selectbox("X axis", cols, index=0, format_func=pretty_label)
        y = col2.selectbox("Y axis", cols, index=1, format_func=pretty_label)

        fig_sc = px.scatter(df, x=x, y=y, color="primary_genre",
                            hover_name="title", opacity=0.6, trendline="ols",
                            labels={x: pretty_label(x), y: pretty_label(y)},
                            title=f"{pretty_label(y)} vs. {pretty_label(x)}")
        fig_sc.update_layout(height=520, showlegend=False)
        st.plotly_chart(fig_sc, use_container_width=True)

        r = df[[x, y]].corr().iloc[0, 1]
        st.metric(f"Correlation r({x}, {y})", f"{r:.3f}")
        strength = "strong" if abs(r) > 0.6 else "moderate" if abs(r) > 0.3 else "weak"
        direction = "positive" if r > 0 else "negative"
        st.info(
            f"This is a **{strength} {direction}** linear correlation. "
            "Remember: correlation ≠ causation."
        )
