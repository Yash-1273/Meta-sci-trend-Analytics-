MetaSci Trend Analytics
=======================

MetaSci Trend Analytics is a meta‑science trend analysis dashboard. It continuously monitors **Reddit discussions** and **ArXiv papers** to surface emerging research topics, quantify their momentum, and predict short‑term breakthrough potential.

The app is built with **Python** and **Streamlit**, and uses **Polars**, **scikit‑learn**, **TextBlob**, **Plotly**, and **wordcloud** for data processing and analytics.

---

Project Overview
----------------

- **Goal**: Detect and visualize scientific and research trends across social (Reddit) and academic (ArXiv) channels.
- **Sources**:
  - Reddit: technology / science‑related subreddits (e.g. r/science, r/Futurology, r/technology, r/Physics, r/chemistry).
  - ArXiv: research papers for selected domains (e.g. superconductivity, perovskites).
- **Interface**: A Streamlit web dashboard showing:
  - Breaking discoveries and high‑impact items.
  - Hype vs. credibility scatter plots.
  - Topic clusters and trend momentum.
  - Short‑term breakthrough forecasts.

---

Data Pipeline and Methods
-------------------------

1. **Collection**
   - `scraper.py`:
     - Uses the Reddit JSON API to fetch posts from science / technology subreddits.
   - `academic.py`:
     - Uses the `arxiv` Python client to query and fetch recent papers in target domains.

2. **Processing and Feature Engineering**
   - `processor.py`:
     - Normalizes and merges Reddit posts and ArXiv entries into **Polars** DataFrames.
     - Derives unified fields such as:
       - `Source` (Reddit / ArXiv)
       - `Title`
       - `Score` (social score, upvotes, or derived impact)
       - `Date`
       - `Citation_Count` (when available)
     - Computes **sentiment** using **TextBlob** on post / paper titles.
     - Builds **daily metrics**:
       - Number of papers per day (`Paper_Count`)
       - Number of social mentions per day (`Social_Mentions`)
       - Aggregated social score (`Total_Social_Score`)
       - Average sentiment (`Avg_Sentiment`)

3. **Topic Modeling and Clustering**
   - Uses **TF‑IDF** vectorization and **KMeans** clustering (from scikit‑learn) on text fields (titles) to assign:
     - `Cluster_Label` (topic/theme label per item).
   - The dashboard then:
     - Shows **top clusters** by size.
     - Uses cluster labels in bar charts (“Top Themes”).

4. **Trend and Breakthrough Analysis**
   - `analysis.py`:
     - Defines a **Breakthrough Score** per day from combined Reddit + ArXiv signals (e.g. weighted by social score, paper count, and sentiment).
     - Computes a **3‑day rolling mean** of the breakthrough score to smooth noise.
     - Fits a **Linear Regression** model on recent history to:
       - Forecast the breakthrough score for the next few days.
       - Provide an approximate confidence band.

5. **Visualization and Dashboard**
   - `app.py` (Streamlit):
     - **Breaking Discoveries** panel:
       - Filters items with strong sentiment, high scores, or breakthrough keywords.
     - **Hype vs. Credibility Scatter**:
       - X‑axis: academic output (`Paper_Count`)
       - Y‑axis: social buzz (`Social_Mentions`)
       - Color: average sentiment (`Avg_Sentiment`)
       - Bubble size: total social score.
     - **Topic Clusters**:
       - Horizontal bar chart of top `Cluster_Label` counts.
     - **Multi‑Channel Momentum**:
       - Time‑series of Reddit vs. ArXiv activity.
     - **Breakthrough Prediction**:
       - Combined plot of historical scores, rolling mean, and forecast with uncertainty band.
     - **Word Cloud**:
       - Word cloud of titles to visualize dominant concepts.

---

Running the Project
-------------------

1. **Create and activate a virtual environment** (recommended).

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Run the Streamlit app**:

```bash
streamlit run app.py
```

The dashboard will open in your browser (usually at `http://localhost:8501`).

---

System Design – Architecture Diagram
------------------------------------

The following diagram describes the high‑level architecture of MetaSci Trend Analytics, from data sources to the Streamlit UI.

```mermaid
flowchart LR
    subgraph Sources
        R[Reddit API<br/>science subreddits]
        A[ArXiv API<br/>research domains]
    end

    subgraph Ingestion
        S[scraper.py<br/>Reddit collector]
        AC[academic.py<br/>ArXiv collector]
    end

    subgraph Processing
        P[processor.py<br/>merge + features<br/>Polars DataFrames]
        C[Clustering<br/>TF‑IDF + KMeans]
        SE[Sentiment<br/>TextBlob]
    end

    subgraph Analysis
        AN[analysis.py<br/>daily metrics<br/>rolling mean + forecast]
    end

    subgraph UI
        ST[app.py<br/>Streamlit dashboard]
    end

    R --> S --> P
    A --> AC --> P
    P --> SE --> P
    P --> C --> P
    P --> AN --> ST
```

This diagram shows how Reddit and ArXiv data flow through dedicated collectors, are transformed into unified analytical tables, and then drive the metrics and visualizations shown in the dashboard.

---

System Design – UI Layout Diagram
---------------------------------

The next diagram focuses on the logical layout of the Streamlit interface (sidebar controls and main analytic panels).

```mermaid
flowchart TB
    subgraph AppShell[MetaSci Trend Analytics UI]
        SB[Sidebar<br/>Refresh button<br/>Days of history slider]

        subgraph MainContent
            HE[Header<br/>Title + description]

            subgraph PanelsRow1
                BD[Breaking Discoveries]
                HC[Hype vs. Credibility<br/>scatter plot]
            end

            subgraph PanelsRow2
                TC[Topic Clusters<br/>bar chart]
                MM[Multi‑Channel Momentum<br/>time‑series]
            end

            subgraph PanelsRow3
                BP[Breakthrough Prediction<br/>history + forecast]
                WC[Word Cloud<br/>titles]
            end

            RD[Raw Data<br/>expandable table]
        end
    end

    SB --> MainContent
    HE --> PanelsRow1 --> PanelsRow2 --> PanelsRow3 --> RD
```

You can export real screenshots from the running Streamlit app (for example `docs/analysis-dashboard.png` and `docs/ui-layout.png`) and reference them here alongside these diagrams, if your Markdown renderer supports images.

