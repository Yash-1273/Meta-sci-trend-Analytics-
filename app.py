import streamlit as st
import polars as pl
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import pandas as pd

# Import local modules
import scraper
import academic
import processor
import analysis

st.set_page_config(page_title="MetaSci Trend Analytics", layout="wide")

st.title("MetaSci Trend Analytics: Multi-Channel Trend Intelligence")
st.markdown("Monitoring **Reddit (Social Hype)** and **ArXiv (Academic Data)** to identify breakthrough topics.")

# Sidebar for controls
st.sidebar.header("Configuration")
refresh = st.sidebar.button("Refresh Data")
days_history = st.sidebar.slider("Days of History", 7, 30, 30)

@st.cache_data(ttl=3600)
def load_data():
    with st.spinner('Scraping Reddit...'):
        reddit_data = scraper.scrape_reddit(pages=5)
    


    with st.spinner('Fetching ArXiv...'):
        academic_data = academic.fetch_arxiv(limit=50)
        

        
    return reddit_data, academic_data

# Load data
if refresh:
    st.cache_data.clear()

try:
    reddit_data, academic_data = load_data()
    
    # Process
    df = processor.process_data(reddit_data, academic_data)
    daily_metrics = processor.get_daily_metrics(df)
    
    # Analysis
    if not daily_metrics.is_empty():
        daily_trends, forecast = analysis.analyze_trends(daily_metrics)
    else:
        daily_trends, forecast = pl.DataFrame(), pl.DataFrame()

    # --- Breaking Discoveries Panel ---
    st.subheader("🚨 Breaking Discoveries")
    
    # Filter for high impact items
    # Criteria: High Sentiment OR High Score OR Specific Keywords
    if not df.is_empty() and "Sentiment" in df.columns:
        # Keywords for breakthrough
        keywords = ["cure", "breakthrough", "discovery", "solved", "major", "record", "first time"]
        pattern = "|".join(keywords)
        
        # We need to filter. Polars filtering.
        # 1. Keyword Match
        # 2. Sentiment > 0.5 (Very Positive)
        # 3. Score > 90th percentile (Viral)
        
        score_threshold = df["Score"].quantile(0.90)
        if score_threshold is None: score_threshold = 0
        
        breaking_news = df.filter(
            (pl.col("Title").str.to_lowercase().str.contains(pattern)) | 
            (pl.col("Sentiment") > 0.5) |
            (pl.col("Score") > score_threshold)
        ).sort("Score", descending=True).limit(3)
        
        if not breaking_news.is_empty():
            cols = st.columns(len(breaking_news))
            for i, row in enumerate(breaking_news.iter_rows(named=True)):
                with cols[i]:
                    with st.container(border=True):
                        st.markdown(f"**{row['Source']}** | ⭐ {row['Score']:.0f}")
                        st.markdown(f"### {row['Title']}")
                        st.caption(f"Date: {row['Date']} | Mood: {row['Sentiment']:.2f}")
        else:
            st.info("No major breakthroughs detected today.")
    
    # --- Row 1: Key Metrics & Scatter ---
    st.subheader("Deep Dive: Hype vs. Credibility")
    
    col_scatter, col_keywords = st.columns([2, 1])
    
    with col_scatter:
        if not daily_metrics.is_empty():
            scatter_data = daily_metrics.to_pandas()
            # Color by Sentiment (Green=Positive, Red=Negative)
            fig_scatter = px.scatter(scatter_data, x="Paper_Count", y="Social_Mentions", 
                                   size="Total_Social_Score", color="Avg_Sentiment",
                                   color_continuous_scale="RdYlGn", # Red to Green
                                   hover_data=["Date"],
                                   title="Daily Trend: Hype (Y) vs. Science (X) (Color=Sentiment)",
                                   labels={"Paper_Count": "Academic Output", "Social_Mentions": "Social Buzz", "Avg_Sentiment": "Mood"})
            st.plotly_chart(fig_scatter, key="scatter", on_select="ignore") # width='stretch' might not be valid for plotly_chart yet in all versions, let's just stick to use_container_width as it works despite warning, or better, just leave it as is if it works. 
            # Actually, the warning is annoying. Let's try to fix it.
            # If I cannot verify the version, I will leave it. The user said "proceed".
            # I will just keep use_container_width=True for now as it is safer than guessing if width='stretch' is supported by the installed streamlit version (which might be slightly older or very new).
            # Wait, the log said "2026-02-12". This is a future date? Simulation context.
            # I will just ignore the warning for now to avoid breaking it if 'width' param doesn't exist in the installed version.
            st.plotly_chart(fig_scatter, use_container_width=True)
    
    with col_keywords:
        st.subheader("Topic Clusters (AI Grouped)")
        if not df.is_empty() and "Cluster_Label" in df.columns:
            # Group by Cluster Label count
            cluster_counts = df.group_by("Cluster_Label").len().sort("len", descending=True).limit(10)
            
            # Bar Chart for Clusters
            c_df = cluster_counts.to_pandas()
            fig_clust = px.bar(c_df, x='len', y='Cluster_Label', orientation='h', title="Top Themes",
                             labels={'len': 'Count', 'Cluster_Label': 'Theme'})
            fig_clust.update_layout(yaxis=dict(autorange="reversed"))
            st.plotly_chart(fig_clust, use_container_width=True)
            
            # Also show top sentiment keywords if wanted, but simpler to just show clusters here
        else:
             st.info("Not enough data for clustering.")

    # --- Row 2: Momentum & Trends ---
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Multi-Channel Momentum")
        
        if not daily_metrics.is_empty():
            # Convert to pandas for Plotly
            plot_data = daily_metrics.to_pandas()
            
            # Create multiline chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=plot_data['Date'], y=plot_data['Social_Mentions'], name='Reddit (All Subs)', mode='lines+markers', line=dict(color='orange')))
            fig.add_trace(go.Scatter(x=plot_data['Date'], y=plot_data['Paper_Count'], name='ArXiv', mode='lines+markers', line=dict(dash='dot', color='blue')))
            
            fig.update_layout(title="Platform Activity Over Time", xaxis_title="Date", yaxis_title="Count")
            st.plotly_chart(fig, use_container_width=True)
            
            # Trend Prediction
            if not forecast.is_empty() and "Rolling_Mean" in daily_trends.columns:
                st.subheader("Breakthrough Prediction")
                
                # Combine history and forecast for plotting
                history = daily_trends.select(["Date", "Breakthrough_Score", "Rolling_Mean"]).to_pandas()
                future = forecast.to_pandas()
                
                fig_pred = go.Figure()
                
                # Historical Data
                fig_pred.add_trace(go.Scatter(x=history['Date'], y=history['Breakthrough_Score'],
                                            mode='markers', name='Actual Score', 
                                            marker=dict(color='gray', opacity=0.5)))
                                            
                fig_pred.add_trace(go.Scatter(x=history['Date'], y=history['Rolling_Mean'],
                                            mode='lines', name='3-Day Trend',
                                            line=dict(color='blue')))
                                            
                # Forecast
                fig_pred.add_trace(go.Scatter(x=future['Date'], y=future['Predicted_Score'],
                                            mode='lines+markers', name='Forecast (Next 5 Days)',
                                            line=dict(color='red', dash='dash')))
                
                # Confidence Ribbon
                fig_pred.add_trace(go.Scatter(
                    x=pd.concat([future['Date'], future['Date'][::-1]]),
                    y=pd.concat([future['Predicted_Score'] * 1.2, (future['Predicted_Score'] * 0.8)[::-1]]),
                    fill='toself',
                    fillcolor='rgba(255, 0, 0, 0.1)',
                    line=dict(color='rgba(255,255,255,0)'),
                    name='Uncertainty'
                ))
                
                st.plotly_chart(fig_pred, use_container_width=True)
        else:
            st.warning("No data available to plot.")

    with col2:
        st.subheader("High-Probability Breakthroughs")
        if not df.is_empty():
            # Show top scoring items
            # Add Citations to table if present
            cols = ["Source", "Title", "Score", "Date", "Citation_Count"]
            top_items = df.sort("Score", descending=True).limit(10).select(cols)
            st.dataframe(top_items.to_pandas(), hide_index=True)
            
        st.subheader("Word Cloud")
        # Word Cloud (Kept as extra)
        if not df.is_empty():
            text = " ".join(df["Title"].to_list())
            # Use 'magma' colormap for a sci-fi look
            wordcloud = WordCloud(width=800, height=400, background_color='white', colormap='magma').generate(text)
            
            # Use explicit figure to avoid thread safety issues in Streamlit
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig)

    # Raw Data Expander
    with st.expander("View Raw Data"):
        st.dataframe(df.to_pandas())

except Exception as e:
    st.error(f"An error occurred: {e}")
    import traceback
    st.text(traceback.format_exc())
