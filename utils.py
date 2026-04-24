"""Data loading and preprocessing utilities for the TMDB 5000 movies dataset."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "tmdb_5000_movies.csv"


def _parse_json_field(value):
    if not isinstance(value, str) or not value.strip():
        return []
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return []


def _extract_names(parsed):
    if not isinstance(parsed, list):
        return []
    return [item.get("name") for item in parsed if isinstance(item, dict) and item.get("name")]


@st.cache_data(show_spinner=False)
def load_movies(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Load the raw TMDB movies CSV (tolerant of mixed encodings)."""
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin-1"):
        try:
            df = pd.read_csv(path, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        df = pd.read_csv(path, encoding="latin-1", errors="replace")
    df = df.loc[:, [c for c in df.columns if not c.startswith("Unnamed")]]
    return df


@st.cache_data(show_spinner=False)
def clean_movies(path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Return a cleaned, analysis-ready movies frame.

    We only keep released movies with non-zero budget and revenue since the
    vast majority of zeros are missing-data markers in TMDB exports.
    """
    df = load_movies(path).copy()

    for col in ["genres", "keywords", "production_companies", "production_countries", "spoken_languages"]:
        parsed = df[col].apply(_parse_json_field)
        df[col + "_list"] = parsed.apply(_extract_names)

    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    df["release_year"] = df["release_date"].dt.year
    df["release_month"] = df["release_date"].dt.month

    for col in ["budget", "revenue", "runtime", "vote_average", "vote_count", "popularity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["primary_genre"] = df["genres_list"].apply(lambda xs: xs[0] if xs else "Unknown")
    df["num_genres"] = df["genres_list"].apply(len)
    df["num_languages"] = df["spoken_languages_list"].apply(len)
    df["num_companies"] = df["production_companies_list"].apply(len)

    analysis = df[
        (df["status"] == "Released")
        & (df["budget"] > 1000)
        & (df["revenue"] > 1000)
        & df["runtime"].notna()
        & (df["runtime"] > 0)
        & df["release_year"].notna()
    ].copy()

    analysis["profit"] = analysis["revenue"] - analysis["budget"]
    analysis["roi"] = analysis["profit"] / analysis["budget"]
    analysis["profitable"] = analysis["profit"] > 0
    analysis["decade"] = (analysis["release_year"] // 10 * 10).astype(int)
    analysis["log_budget"] = np.log10(analysis["budget"])
    analysis["log_revenue"] = np.log10(analysis["revenue"])

    analysis["budget_tier"] = pd.qcut(
        analysis["budget"], 3, labels=["Low budget", "Mid budget", "High budget"]
    )
    analysis["revenue_tier"] = pd.qcut(
        analysis["revenue"], 3, labels=["Low revenue", "Mid revenue", "High revenue"]
    )

    return analysis.reset_index(drop=True)


def numeric_columns() -> list[str]:
    """Canonical numeric columns the user can explore."""
    return [
        "budget",
        "revenue",
        "profit",
        "roi",
        "popularity",
        "runtime",
        "vote_average",
        "vote_count",
        "release_year",
        "num_genres",
        "num_languages",
        "num_companies",
    ]


def pretty_label(col: str) -> str:
    return {
        "budget": "Budget (USD)",
        "revenue": "Revenue (USD)",
        "profit": "Profit (USD)",
        "roi": "Return on Investment",
        "popularity": "Popularity score",
        "runtime": "Runtime (minutes)",
        "vote_average": "Average vote (0–10)",
        "vote_count": "Vote count",
        "release_year": "Release year",
        "num_genres": "Number of genres",
        "num_languages": "Number of languages",
        "num_companies": "Number of production companies",
    }.get(col, col.replace("_", " ").title())


def explode_genres(df: pd.DataFrame) -> pd.DataFrame:
    """Return a long-format frame with one row per (movie, genre)."""
    out = df[["title", "genres_list", "budget", "revenue", "profit", "roi",
              "vote_average", "popularity", "release_year"]].copy()
    out = out.explode("genres_list").rename(columns={"genres_list": "genre"})
    return out.dropna(subset=["genre"])


def format_currency(x: float) -> str:
    if pd.isna(x):
        return "—"
    abs_x = abs(x)
    if abs_x >= 1e9:
        return f"${x/1e9:.2f}B"
    if abs_x >= 1e6:
        return f"${x/1e6:.2f}M"
    if abs_x >= 1e3:
        return f"${x/1e3:.1f}K"
    return f"${x:,.0f}"
