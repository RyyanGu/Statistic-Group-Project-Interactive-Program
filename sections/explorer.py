"""Free-form interactive explorer + data download."""

import io

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import clean_movies, numeric_columns, pretty_label


def render() -> None:
    st.title("🔍 Interactive Explorer")
    st.caption("Build your own scatter plot across any two variables — with filters and a download.")

    df = clean_movies()

    # ----- Filters -----
    with st.sidebar:
        st.markdown("### Explorer filters")
        year_min, year_max = int(df["release_year"].min()), int(df["release_year"].max())
        year_range = st.slider("Release year", year_min, year_max, (year_min, year_max))
        genres = sorted(df["primary_genre"].unique())
        chosen_genres = st.multiselect("Primary genre", genres, default=genres)
        min_votes = st.slider("Minimum vote count", 0, int(df["vote_count"].max()), 50)
        min_budget = st.slider("Minimum budget (USD)", 0, int(df["budget"].quantile(0.99)), 0, step=1_000_000)

    filt = df[
        (df["release_year"].between(*year_range))
        & (df["primary_genre"].isin(chosen_genres))
        & (df["vote_count"] >= min_votes)
        & (df["budget"] >= min_budget)
    ]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Movies after filter", f"{len(filt):,}")
    c2.metric("Mean revenue", f"${filt['revenue'].mean():,.0f}" if len(filt) else "—")
    c3.metric("Mean rating", f"{filt['vote_average'].mean():.2f}" if len(filt) else "—")
    c4.metric("Mean ROI", f"{filt['roi'].mean():.1f}×" if len(filt) else "—")

    if len(filt) == 0:
        st.warning("No movies match these filters.")
        return

    # ----- Scatter builder -----
    st.subheader("Custom scatter")
    cols = st.columns(4)
    x = cols[0].selectbox("X axis", numeric_columns(), index=0, format_func=pretty_label)
    y = cols[1].selectbox("Y axis", numeric_columns(), index=1, format_func=pretty_label)
    color = cols[2].selectbox("Color", ["primary_genre", "budget_tier", "decade", "profitable", "none"])
    trend = cols[3].selectbox("Trend line", ["none", "ols", "lowess"])

    scatter_kwargs = dict(
        data_frame=filt, x=x, y=y, hover_name="title",
        hover_data=["release_year", "primary_genre", "revenue", "budget"],
        opacity=0.65,
        labels={x: pretty_label(x), y: pretty_label(y)},
    )
    if color != "none":
        scatter_kwargs["color"] = color
    if trend != "none":
        scatter_kwargs["trendline"] = trend

    fig = px.scatter(**scatter_kwargs)
    fig.update_layout(height=560)
    st.plotly_chart(fig, use_container_width=True)

    # ----- Revenue-focused summary -----
    st.subheader("Top 10 earning movies in the current filter")
    st.dataframe(
        filt.nlargest(10, "revenue")[
            ["title", "release_year", "primary_genre", "budget", "revenue",
             "profit", "vote_average", "popularity"]
        ],
        hide_index=True, use_container_width=True,
    )

    # ----- Download -----
    buffer = io.BytesIO()
    export = filt[
        ["title", "release_year", "primary_genre", "budget", "revenue",
         "profit", "roi", "runtime", "vote_average", "vote_count", "popularity"]
    ]
    export.to_csv(buffer, index=False)
    st.download_button(
        "📥 Download filtered data (CSV)",
        data=buffer.getvalue(),
        file_name="tmdb_filtered.csv",
        mime="text/csv",
    )
