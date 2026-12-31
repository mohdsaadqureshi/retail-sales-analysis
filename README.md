# Retail Sales Analysis

Analysis of 5,000 synthetic retail orders from 2025, using Python, pandas and Matplotlib.

![Dashboard](dashboard.png)

## Key findings
- Electronics earns the most revenue but has an 11.9% margin, against 34% for Clothing.
- Margin falls from 23.6% with no discount to 1% at a 30% discount.
- October is the strongest month and April the weakest.

The data is randomly generated, so these patterns reflect how it was created, not a real business.

## Run it
    pip install -r requirements.txt
    python generate_data.py
    python analysis.py

Full tables are in [REPORT.md](REPORT.md).
