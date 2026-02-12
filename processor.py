import polars as pl
import numpy as np
from textblob import TextBlob
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

def process_data(reddit_data, academic_data):
    """
    Combines Reddit and ArXiv data into a single Polars DataFrame.
    Calculates Breakthrough Score.
    """
    
    # Create DataFrames
    df_reddit = pl.DataFrame(reddit_data) if reddit_data else pl.DataFrame(schema={'Source': str, 'Title': str, 'Date': str, 'Score': float})
    df_academic = pl.DataFrame(academic_data) if academic_data else pl.DataFrame(schema={'Source': str, 'Title': str, 'Date': str, 'Score': float})
    
    # Ensure Score is float
    if not df_reddit.is_empty():
        df_reddit = df_reddit.with_columns(pl.col("Score").cast(pl.Float64))
    if not df_academic.is_empty():
        df_academic = df_academic.with_columns(pl.col("Score").cast(pl.Float64))

    # Standardize columns if necessary (already matching schemas mostly)
    # Select common columns for the combined view
    # 'Citation_Count' might be missing in Reddit/Nitter
    if "Citation_Count" not in df_reddit.columns:
        df_reddit = df_reddit.with_columns(pl.lit(0).alias("Citation_Count").cast(pl.Int64))
    else:
        df_reddit = df_reddit.with_columns(pl.col("Citation_Count").cast(pl.Int64))
        
    if "Citation_Count" not in df_academic.columns:
         df_academic = df_academic.with_columns(pl.lit(0).alias("Citation_Count").cast(pl.Int64))
    else:
         df_academic = df_academic.with_columns(pl.col("Citation_Count").cast(pl.Int64))

    common_cols = ['Source', 'Title', 'Date', 'Score', 'Citation_Count']
    
    # Handle empty cases
    if df_reddit.is_empty() and df_academic.is_empty():
        return pl.DataFrame(schema={c: str for c in common_cols}).with_columns(pl.col("Score").cast(pl.Float64))

    # Join or Concatenate
    # We want a vertical concatenation
    df_combined = pl.concat([
        df_reddit.select(common_cols), 
        df_academic.select(common_cols)
    ], how="vertical")
    
    # Date conversion to Date type
    df_combined = df_combined.with_columns(
        pl.col("Date").str.strptime(pl.Date, "%Y-%m-%d")
    )
    
    # --- Advanced Analytics ---
    
    # 1. Sentiment Analysis
    # We need to extract titles to Python list to use TextBlob efficiently (Polars apply is valid too but list is easy)
    titles = df_combined["Title"].to_list()
    sentiments = []
    for t in titles:
        try:
            sentiments.append(TextBlob(t).sentiment.polarity)
        except:
            sentiments.append(0.0)
            
    # Add Sentiment Column
    df_combined = df_combined.with_columns(pl.Series(name="Sentiment", values=sentiments).cast(pl.Float64))
    
    # 2. Topic Clustering
    # Only cluster if we have enough data
    if len(titles) > 5:
        try:
            vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
            X = vectorizer.fit_transform(titles)
            
            # Simple heuristic for k: 5 clusters or sqrt(N)/2
            k = 5
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(X)
            
            clusters = kmeans.labels_
            
            # Add Cluster Column
            df_combined = df_combined.with_columns(pl.Series(name="Cluster", values=clusters))
            
            # Identify Cluster Terms (for display)
            # We'll calculate this and map it back or just return a separate object?
            # For simplicity, let's just leave the ID in the dataframe and calculate names in the App or here.
            # Let's try to assign a 'Cluster_Name' directly here.
            
            order_centroids = kmeans.cluster_centers_.argsort()[:, ::-1]
            terms = vectorizer.get_feature_names_out()
            
            cluster_names_map = {}
            for i in range(k):
                top_terms = [terms[ind] for ind in order_centroids[i, :3]] # Top 3 terms
                cluster_names_map[i] = ", ".join(top_terms)
            
            # Map ID to Name
            # Polars map_dict is deprecated or moved? replace implies stricter types. 
            # Let's just iterate or use join. 
            cluster_names = [cluster_names_map[c] for c in clusters]
            df_combined = df_combined.with_columns(pl.Series(name="Cluster_Label", values=cluster_names))
            
        except Exception as e:
            print(f"Clustering failed: {e}")
            df_combined = df_combined.with_columns(pl.lit("Uncategorized").alias("Cluster_Label"))
            df_combined = df_combined.with_columns(pl.lit(-1).alias("Cluster"))
    else:
        df_combined = df_combined.with_columns(pl.lit("Uncategorized").alias("Cluster_Label"))
        df_combined = df_combined.with_columns(pl.lit(-1).alias("Cluster"))

    # Return the enriched data
    return df_combined

def get_daily_metrics(df):
    """
    Aggregates data by Date to calculate daily scores.
    """
    if df.is_empty():
        return pl.DataFrame()
        
    # Group by Date
    # We need to distinguish counts from Reddit (Social) and ArXiv (Paper)
    
    # Create pivot-like structure or just filter and count
    daily = df.group_by("Date").agg([
        pl.col("Source").filter(pl.col("Source") == "ArXiv").count().alias("Paper_Count"),
        # Consolidate all Reddit (starts with 'Reddit') into Social Mentions
        pl.col("Source").filter(pl.col("Source").str.starts_with("Reddit")).count().alias("Social_Mentions"),
        # We can also track total score
        pl.col("Score").filter(pl.col("Source").str.starts_with("Reddit")).sum().alias("Total_Social_Score"),
        # Average Sentiment
        pl.col("Sentiment").mean().alias("Avg_Sentiment")
    ]).sort("Date")
    
    # Calculate Breakthrough Score
    # Log(Social Mentions + 1) to avoid log(0)
    daily = daily.with_columns(
        (pl.col("Paper_Count") * (pl.col("Social_Mentions") + 1).log()).alias("Breakthrough_Score")
    )
    
    return daily

if __name__ == "__main__":
    # Mock data test
    r_data = [{'Source': 'Reddit', 'Title': 'A', 'Date': '2023-01-01', 'Score': 100}]
    a_data = [{'Source': 'ArXiv', 'Title': 'B', 'Date': '2023-01-01', 'Score': 10}]
    
    df = process_data(r_data, a_data)
    print("Combined:")
    print(df)
    
    metrics = get_daily_metrics(df)
    print("\nMetrics:")
    print(metrics)
