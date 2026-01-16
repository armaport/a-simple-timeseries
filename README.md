# a-simple-timeseries
simple time series ml
#this tool is written for date format issues using excel in other #languages.
# Time Series Analysis & DateTime Handler

A comprehensive toolkit for handling datetime operations and selecting appropriate machine learning methods for time series forecasting and analysis.

## Overview

This project addresses two critical challenges in time series analysis:
- **DateTime Management**: Robust handling of various datetime formats, timezones, and edge cases
- **ML Method Selection**: Guided selection of the most appropriate machine learning algorithms based on data characteristics

## Features

### DateTime Operations
- **Automatic date parsing** for multiple formats (including Turkish dd/mm/yyyy format)
- **Timezone handling** and DST transition management
- **Missing timestamp detection** and intelligent filling
- **Flexible resampling** (monthly, weekly, daily aggregation)
- **Date range generation** with business day logic

### Time Series Forecasting
- **ARIMA-based forecasting** for trend analysis
- **Multi-subsector support** with individual model training
- **Confidence intervals** (95% bounds) for uncertainty quantification
- **Automated data aggregation** by time periods
- **Visual analytics** with matplotlib charts
- **Excel export** for easy sharing and further analysis

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/subsector-forecast.git
cd subsector-forecast

# Install required packages
pip install -r requirements.txt
```

### Requirements
```
pandas>=1.5.0
numpy>=1.21.0
statsmodels>=0.13.0
matplotlib>=3.5.0
python-dateutil>=2.8.0
openpyxl>=3.0.0
```

## Quick Start

### Command Line Usage
```bash
# Basic usage with default parameters
python subsector_forecast.py --input data/project_data.xlsx

# Custom parameters
python subsector_forecast.py \
    --input data/your_data.xlsx \
    --output results \
    --periods 36 \
    --date-format "%d/%m/%Y"
```

### Python Script Usage
```python
from subsector_forecast import SubsectorForecaster

# Initialize forecaster
forecaster = SubsectorForecaster(
    data_path="data/project_data.xlsx",
    output_path="output",
    forecast_periods=24
)

# Run complete pipeline
results = forecaster.run_full_pipeline(date_format="%d/%m/%Y")

# Or run step by step
forecaster.load_and_preprocess_data()
forecaster.aggregate_by_subsector()
final_results = forecaster.forecast_all_subsectors()
forecaster.save_results(final_results)
```

## DateTime Handler Usage

### Input Data Format
Your Excel file should contain at minimum:
- `date`: Date column (supports various formats)
- `subsector`: Category/subsector identifier
- `project_name`: Project identifier for counting

Example:
```
date          | subsector  | project_name
-------------|------------|-------------
15/01/2024   | Tech       | Project_A
20/01/2024   | Finance    | Project_B
```

### Handling Different Date Formats
```python
# Turkish format (default): dd/mm/yyyy
forecaster.run_full_pipeline(date_format="%d/%m/%Y")

# US format: mm/dd/yyyy
forecaster.run_full_pipeline(date_format="%m/%d/%Y")

# ISO format: yyyy-mm-dd
forecaster.run_full_pipeline(date_format="%Y-%m-%d")
```

### Custom Aggregation
```python
# Monthly aggregation (default)
df["month_start"] = df["date"].dt.to_period("M").dt.to_timestamp()

# Weekly aggregation
df["week_start"] = df["date"].dt.to_period("W").dt.to_timestamp()

# Quarterly aggregation
df["quarter_start"] = df["date"].dt.to_period("Q").dt.to_timestamp()
```

## Forecasting Methods

This project uses **ARIMA (AutoRegressive Integrated Moving Average)** models for time series forecasting.

### Why ARIMA?
- Handles trend and seasonality patterns
- Provides statistical confidence intervals
- Works well with monthly aggregated data
- Interpretable results for business stakeholders

### Model Configuration
Current implementation uses ARIMA(1,1,1):
- **p=1**: Autoregressive order (uses 1 past value)
- **d=1**: Differencing order (removes trend)
- **q=1**: Moving average order (smooths errors)

### Future Enhancements
The modular design allows easy integration of:
- **Statistical methods**: SARIMA, ETS, Prophet
- **Machine learning**: XGBoost, Random Forest, LightGBM  
- **Deep learning**: LSTM, GRU for complex patterns
- **Auto-tuning**: Grid search for optimal parameters

## Documentation

Detailed documentation is available in the `/docs` folder:
- [DateTime Handling Guide](docs/datetime_guide.md)
- [ML Selection Criteria](docs/ml_selection.md)
- [API Reference](docs/api_reference.md)
- [Examples](docs/examples.md)

## Project Structure

```
subsector-forecast/
├── subsector_forecast.py      # Main forecasting script
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── LICENSE                     # License information
├── .gitignore                  # Git ignore rules
├── data/                       # Input data directory
│   └── project_data.xlsx       # Sample data (not tracked)
├── output/                     # Output directory (generated)
│   ├── Subsector_Forecast_24M.xlsx
│   └── forecast_*.png
├── tests/                      # Unit tests
│   ├── test_datetime.py
│   └── test_forecasting.py
├── docs/                       # Documentation
│   ├── usage_guide.md
│   └── api_reference.md
└── examples/                   # Example notebooks
    └── tutorial.ipynb
```

## Requirements

**Python Version**: 3.8+

**Dependencies**:
- pandas >= 1.5.0
- numpy >= 1.21.0
- statsmodels >= 0.13.0
- matplotlib >= 3.5.0
- python-dateutil >= 2.8.0
- openpyxl >= 3.0.0

Install all dependencies:
```bash
pip install -r requirements.txt
```

## Contributing

Contributions are welcome! Please read our [Contributing Guidelines](CONTRIBUTING.md) before submitting pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Testing

Run the test suite:

```bash
pytest tests/
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with insights from time series forecasting research
- Inspired by common pain points in datetime handling across projects
- Community feedback and contributions

## Contact

For questions or support, please open an issue or contact [your-email@example.com]

## Roadmap

- [ ] Add support for additional ML models (Prophet, XGBoost)
- [ ] Implement automatic ARIMA parameter tuning
- [ ] Add model performance metrics and validation
- [ ] Support for additional datetime formats
- [ ] Interactive dashboard for visualization
- [ ] API endpoint for real-time forecasting
- [ ] Support for exogenous variables
- [ ] Batch processing for multiple files