# Sales & Revenue Analysis Dashboard

An interactive dashboard for analyzing sales and revenue data, built with Python, Streamlit and Plotly. Load sales data from an Excel or CSV file and explore KPIs, trends and product performance through filters and charts.

## Features

- **Data import:** upload `.csv`, `.xlsx` or `.xls` files; built-in sample data is used when no file is provided
- **KPIs:** Total Sales, Total Revenue, Total Orders and Average Order Value
- **Visualizations:**
  - Sales over time (line chart)
  - Revenue by product (bar chart)
  - Sales distribution by product (pie chart)
- **Filters:** date range and product selection, applied to all KPIs and charts
- **Data view:** table of the currently filtered records

## Tech Stack

- [Python](https://www.python.org/) 3.9+
- [Streamlit](https://streamlit.io/) for the web interface
- [Plotly](https://plotly.com/python/) for interactive charts
- [pandas](https://pandas.pydata.org/) and [NumPy](https://numpy.org/) for data processing
- [openpyxl](https://openpyxl.readthedocs.io/) for Excel file support

## Project Structure

```
.
├── app.py                  # Dashboard application
├── requirements.txt        # Python dependencies
├── sample_sales_data.xlsx  # Example dataset for testing uploads
└── README.md
```

## Getting Started

```bash
git clone https://github.com/drupathdvivek/data_analysis.git
cd data_analysis

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

The application runs at `http://localhost:8501`.

## Data Format

Uploaded files should contain the following columns. Column names are case-insensitive.

| Column | Required | Description |
|---|---|---|
| `Date` | Yes | Order date |
| `Product` | Yes | Product name |
| `Quantity` | Yes | Units sold |
| `Revenue` | Yes* | Revenue per order. *Optional if `Unit Price` is provided; revenue is then calculated as `Quantity × Unit Price` |
| `Order ID` | No | Unique order identifier. If absent, each row is counted as one order |

Rows with missing or invalid values in required columns are excluded.

A sample file, `sample_sales_data.xlsx`, is included for reference.

## Metrics

| Metric | Definition |
|---|---|
| Total Sales | Total units sold (sum of `Quantity`) |
| Total Revenue | Sum of `Revenue` |
| Total Orders | Count of unique `Order ID` values |
| Average Order Value | Total Revenue ÷ Total Orders |

The currency symbol can be changed via the `CURRENCY` constant at the top of `app.py`.

## Notes

- The sales-over-time chart is aggregated daily for ranges of up to 60 days and monthly for longer ranges.
