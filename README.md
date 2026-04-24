# 🎬 What Drives a Movie's Revenue?

An interactive statistics project on the TMDB 5000 Movies dataset.
**Statistics for Business & Economics — Group Project (Option 2).**

## Research question
> Which factors — budget, popularity, runtime, genre, ratings — best explain
> a movie's box-office revenue?

---

## ▶️ How to run it (easiest)

### Windows
1. Make sure **Python 3.10 or newer** is installed.
   If not, download it from <https://www.python.org/downloads/> and tick
   **"Add python.exe to PATH"** during installation.
2. **Double-click `run_windows.bat`.**
   First launch takes 1–2 minutes while it downloads the required packages.
   A browser tab will open automatically at <http://localhost:8501>.

### Mac / Linux
1. Install Python 3.10+ (usually pre-installed on Mac; otherwise get it
   from <https://www.python.org/downloads/> or via `brew install python`).
2. In Finder / Files, right-click **`run_mac_linux.command`** →
   **Get Info** → check **Allow execution as a program** (Linux) or simply
   double-click on Mac (you may need to right-click → Open the first time).

### Manual / advanced
```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

---

## 🌐 Want a shareable online link?

The project works on **Streamlit Community Cloud** (free):

1. Create a free account at <https://share.streamlit.io>.
2. Push this folder to a public GitHub repository.
3. On Streamlit Cloud, click **New app**, pick the repo, and set
   the main file to `app.py`.
4. Share the public URL with your group — no install required on their side.

It also works on [Hugging Face Spaces](https://huggingface.co/new-space)
(choose **Streamlit** as the SDK).

---

## What's inside

| Section | Course topic covered |
|---|---|
| 🏠 Project Overview | Motivation, dataset description, variable glossary |
| 📊 Descriptive Statistics | Mean / median / SD / quartiles / skew / kurtosis |
| 📈 Data Visualization | Distributions, by genre, over time, correlation heatmap |
| 🎲 Sampling & CLT | Simple / systematic / stratified sampling + live CLT demo |
| 🎯 Probability | Marginal, conditional, and Bayes-style probabilities |
| 📏 Confidence Intervals | CI for means (t and bootstrap), proportions, groups |
| 🧪 Hypothesis Testing | Two-sample t-tests, chi-square, correlation test |
| 📉 Regression | Simple OLS, multiple regression, revenue predictor |
| 🔍 Interactive Explorer | Custom scatter plots + filters + CSV download |
| 📘 Glossary & Takeaways | Executive summary + glossary + group template |

Every section is interactive — users pick variables, significance
levels, sample sizes, confidence levels, filters, etc.

## Project structure

```
movie_stats_project/
├── run_windows.bat         ← double-click on Windows
├── run_mac_linux.command   ← double-click on Mac / Linux
├── app.py                  ← entry point
├── utils.py                ← data loading / cleaning / helpers
├── requirements.txt
├── README.md
├── data/
│   └── tmdb_5000_movies.csv
└── sections/
    ├── overview.py
    ├── descriptive.py
    ├── visualize.py
    ├── sampling.py
    ├── probability.py
    ├── confidence.py
    ├── hypothesis.py
    ├── regression.py
    ├── explorer.py
    └── glossary.py
```

## Data source
TMDB 5000 Movies Dataset — a public Kaggle export of
[The Movie Database](https://www.themoviedb.org) metadata. 4,803 films with
budget, revenue, runtime, rating, popularity, genres, and more. The app
filters to ~3,200 films with valid (non-zero) budget, revenue, and runtime.
