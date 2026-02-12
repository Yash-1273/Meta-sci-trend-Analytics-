import polars as pl
import numpy as np
from sklearn.linear_model import LinearRegression
import datetime

def analyze_trends(daily_df):
    """
    Takes daily aggregated data (from processor.get_daily_metrics).
    Calculates 3-day rolling mean.
    Predicts next 5 days trend.
    Returns:
        - daily_df with 'Rolling_Mean'
        - forecast_df with future dates and 'Predicted_Score'
    """
    if daily_df.is_empty():
        return daily_df, pl.DataFrame()
        
    # 1. Calculate 3-day rolling mean of 'Breakthrough_Score'
    # Polars rolling functions require sorted by date (handled in processor)
    
    # Rolling mean
    daily_df = daily_df.with_columns(
        pl.col("Breakthrough_Score").rolling_mean(window_size=3).alias("Rolling_Mean")
    )
    
    # Filter out nulls from rolling mean for regression training if needed, 
    # but we can use the raw score for regression or the rolling mean. 
    # Prompt says "Predict ... using a ... Trend line".
    # Usually better to fit on the actual history.
    
    # Prepare for Linear Regression
    # X = Days since start, Y = Breakthrough_Score (or Rolling Mean if we want smoother prediction)
    
    valid_data = daily_df.drop_nulls(subset=["Breakthrough_Score"])
    
    if len(valid_data) < 2:
        # Not enough data to predict
        return daily_df, pl.DataFrame()
        
    # Convert dates to ordinal for regression
    dates = valid_data["Date"].to_list()
    y = valid_data["Breakthrough_Score"].to_numpy()
    
    # Use ordinal dates
    X = np.array([d.toordinal() for d in dates]).reshape(-1, 1)
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict next 5 days
    last_date = dates[-1]
    future_dates = [last_date + datetime.timedelta(days=i) for i in range(1, 6)]
    future_X = np.array([d.toordinal() for d in future_dates]).reshape(-1, 1)
    
    predictions = model.predict(future_X)
    
    forecast_df = pl.DataFrame({
        "Date": future_dates,
        "Predicted_Score": predictions
    })
    
    return daily_df, forecast_df

if __name__ == "__main__":
    # Test
    import processor
    
    # Create dummy data spanning a few days
    r_data = [
        {'Source': 'Reddit', 'Title': 'A', 'Date': '2023-01-01', 'Score': 100},
        {'Source': 'Reddit', 'Title': 'B', 'Date': '2023-01-02', 'Score': 150},
        {'Source': 'Reddit', 'Title': 'C', 'Date': '2023-01-03', 'Score': 120},
        {'Source': 'Reddit', 'Title': 'D', 'Date': '2023-01-04', 'Score': 200},
    ]
    a_data = [
        {'Source': 'ArXiv', 'Title': 'P1', 'Date': '2023-01-01', 'Score': 10},
        {'Source': 'ArXiv', 'Title': 'P2', 'Date': '2023-01-02', 'Score': 10},
        {'Source': 'ArXiv', 'Title': 'P3', 'Date': '2023-01-04', 'Score': 10},
    ]
    
    df = processor.process_data(r_data, a_data)
    daily = processor.get_daily_metrics(df)
    
    daily_with_ma, forecast = analyze_trends(daily)
    
    print("Daily Analysis:")
    print(daily_with_ma)
    print("\nForecast:")
    print(forecast)
