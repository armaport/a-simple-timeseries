"""
Subsector Trend Forecast (24-Month Ahead)
==========================================
This script performs time series forecasting for project counts across different subsectors
using ARIMA models. It handles datetime parsing, data aggregation, and generates forecasts
with confidence intervals.

Author: Your Name
Date: January 2026
"""

import pandas as pd
import numpy as np
from datetime import datetime
from dateutil.relativedelta import relativedelta
from statsmodels.tsa.arima.model import ARIMA
import matplotlib.pyplot as plt
import warnings
import os
import argparse

warnings.filterwarnings("ignore")


class SubsectorForecaster:
    """
    A class to handle subsector-level time series forecasting.
    
    Attributes:
        data_path (str): Path to input Excel file
        output_path (str): Path to save forecast results
        forecast_periods (int): Number of months to forecast ahead
    """
    
    def __init__(self, data_path, output_path="output", forecast_periods=24):
        """
        Initialize the SubsectorForecaster.
        
        Args:
            data_path (str): Path to the input data file
            output_path (str): Directory to save outputs
            forecast_periods (int): Number of periods to forecast
        """
        self.data_path = data_path
        self.output_path = output_path
        self.forecast_periods = forecast_periods
        self.df = None
        self.df_agg = None
        self.results = []
        
        # Create output directory if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
    
    def load_and_preprocess_data(self, date_format="%d/%m/%Y"):
        """
        Load data from Excel and preprocess datetime columns.
        
        Args:
            date_format (str): Format string for parsing dates
        
        Returns:
            pd.DataFrame: Preprocessed dataframe
        """
        print(f"Loading data from: {self.data_path}")
        self.df = pd.read_excel(self.data_path)
        
        # Convert date (handles Turkish format: dd/mm/yyyy by default)
        self.df["date"] = pd.to_datetime(self.df["date"], format=date_format)
        
        print(f"Data loaded successfully. Shape: {self.df.shape}")
        print(f"Date range: {self.df['date'].min()} to {self.df['date'].max()}")
        
        return self.df
    
    def aggregate_by_subsector(self):
        """
        Aggregate data by subsector and month.
        
        Returns:
            pd.DataFrame: Aggregated dataframe
        """
        # Create month_start column
        self.df["month_start"] = self.df["date"].dt.to_period("M").dt.to_timestamp()
        
        # Aggregate by subsector and month
        self.df_agg = self.df.groupby(["subsector", "month_start"], as_index=False).agg(
            project_count=("project_name", "count")
        )
        
        print(f"Aggregated data by {self.df_agg['subsector'].nunique()} subsectors")
        
        return self.df_agg
    
    def forecast_subsector(self, subsector_data, subsector_name):
        """
        Forecast for a single subsector using ARIMA.
        
        Args:
            subsector_data (pd.DataFrame): Data for specific subsector
            subsector_name (str): Name of the subsector
        
        Returns:
            pd.DataFrame: Combined historical and forecast data
        """
        temp = subsector_data.copy()
        temp = temp.sort_values("month_start")
        
        # Build time series
        ts_data = temp.set_index("month_start")["project_count"]
        
        # Fit ARIMA model
        try:
            model = ARIMA(ts_data, order=(1, 1, 1))
            fit = model.fit()
            
            # Forecast ahead
            forecast = fit.get_forecast(steps=self.forecast_periods)
            
            # Generate forecast dates
            fc_index = [
                ts_data.index[-1] + relativedelta(months=i) 
                for i in range(1, self.forecast_periods + 1)
            ]
            
            # Create forecast dataframe
            fc_df = pd.DataFrame({
                "subsector": subsector_name,
                "month_start": fc_index,
                "forecast_24m": forecast.predicted_mean.values,
                "LCL_95": forecast.conf_int(alpha=0.05).iloc[:, 0].values,
                "UCL_95": forecast.conf_int(alpha=0.05).iloc[:, 1].values
            })
            
            # Merge actual and forecast
            temp["forecast_24m"] = np.nan
            temp["LCL_95"] = np.nan
            temp["UCL_95"] = np.nan
            
            combined = pd.concat([temp, fc_df], ignore_index=True)
            
            print(f"✓ Forecast completed for subsector: {subsector_name}")
            return combined
            
        except Exception as e:
            print(f"✗ Error forecasting {subsector_name}: {str(e)}")
            return None
    
    def forecast_all_subsectors(self):
        """
        Generate forecasts for all subsectors.
        
        Returns:
            pd.DataFrame: Combined results for all subsectors
        """
        print(f"\nStarting forecast for all subsectors...")
        
        for sub in self.df_agg["subsector"].unique():
            subsector_data = self.df_agg[self.df_agg["subsector"] == sub].copy()
            result = self.forecast_subsector(subsector_data, sub)
            
            if result is not None:
                self.results.append(result)
        
        final_df = pd.concat(self.results, ignore_index=True)
        print(f"\n✓ All forecasts completed successfully!")
        
        return final_df
    
    def plot_subsector_forecast(self, subsector_name, final_df, save=True):
        """
        Plot forecast for a specific subsector.
        
        Args:
            subsector_name (str): Name of subsector to plot
            final_df (pd.DataFrame): DataFrame containing forecasts
            save (bool): Whether to save the plot
        """
        plot_df = final_df[final_df["subsector"] == subsector_name]
        
        plt.figure(figsize=(12, 6))
        plt.plot(
            plot_df["month_start"], 
            plot_df["project_count"], 
            label="Actual", 
            color="blue", 
            linewidth=2
        )
        plt.plot(
            plot_df["month_start"], 
            plot_df["forecast_24m"], 
            label="Forecast", 
            color="red", 
            linestyle="--", 
            linewidth=2
        )
        plt.fill_between(
            plot_df["month_start"], 
            plot_df["LCL_95"], 
            plot_df["UCL_95"], 
            color="pink", 
            alpha=0.3, 
            label="95% Confidence Interval"
        )
        
        plt.title(f"24-Month Forecast for Subsector: {subsector_name}", fontsize=14, fontweight='bold')
        plt.xlabel("Month", fontsize=12)
        plt.ylabel("Project Count", fontsize=12)
        plt.legend(loc='best')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save:
            plot_path = os.path.join(self.output_path, f"forecast_{subsector_name}.png")
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to: {plot_path}")
        
        plt.show()
    
    def save_results(self, final_df, filename="Subsector_Forecast_24M.xlsx"):
        """
        Save forecast results to Excel file.
        
        Args:
            final_df (pd.DataFrame): DataFrame to save
            filename (str): Output filename
        """
        output_file = os.path.join(self.output_path, filename)
        final_df.to_excel(output_file, index=False)
        print(f"\n✓ Results saved to: {output_file}")
    
    def run_full_pipeline(self, date_format="%d/%m/%Y", plot_first=True):
        """
        Execute the complete forecasting pipeline.
        
        Args:
            date_format (str): Format for parsing dates
            plot_first (bool): Whether to plot the first subsector
        
        Returns:
            pd.DataFrame: Final forecast results
        """
        print("=" * 70)
        print("SUBSECTOR TREND FORECAST - 24 MONTHS AHEAD")
        print("=" * 70)
        
        # Load and preprocess
        self.load_and_preprocess_data(date_format)
        
        # Aggregate
        self.aggregate_by_subsector()
        
        # Forecast
        final_df = self.forecast_all_subsectors()
        
        # Plot first subsector as example
        if plot_first and len(final_df["subsector"].unique()) > 0:
            example_sub = final_df["subsector"].unique()[0]
            self.plot_subsector_forecast(example_sub, final_df)
        
        # Save results
        self.save_results(final_df)
        
        print("=" * 70)
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        
        return final_df


def main():
    """Main function to run the forecasting script."""
    parser = argparse.ArgumentParser(description='Subsector Time Series Forecasting')
    parser.add_argument(
        '--input', 
        type=str, 
        default='data/project_data.xlsx',
        help='Path to input Excel file'
    )
    parser.add_argument(
        '--output', 
        type=str, 
        default='output',
        help='Output directory for results'
    )
    parser.add_argument(
        '--periods', 
        type=int, 
        default=24,
        help='Number of months to forecast'
    )
    parser.add_argument(
        '--date-format', 
        type=str, 
        default='%d/%m/%Y',
        help='Date format in input file'
    )
    
    args = parser.parse_args()
    
    # Initialize forecaster
    forecaster = SubsectorForecaster(
        data_path=args.input,
        output_path=args.output,
        forecast_periods=args.periods
    )
    
    # Run pipeline
    forecaster.run_full_pipeline(date_format=args.date_format)


if __name__ == "__main__":
    main()