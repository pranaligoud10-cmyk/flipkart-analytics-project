# Flipkart Analytics Project

**Author:** Pranali Goud

## 1. Project Overview

This project focuses on analysing Flipkart product data to generate meaningful business insights using Python, SQL, Streamlit and Power BI.

## 2. Project Objectives

- Analyse products across different categories and subcategories.
- To Understand product pricing and discount patterns.
- Analyse customer ratings and reviews.
- Identify top-performing brands and sellers.
- Build interactive dashboards for business insights.

## 3. Technologies Used

- Python (Pandas, Matplotlib, Seaborn, Plotly)
- SQL / MySQL (SQLAlchemy, PyMySQL)
- Streamlit
- Power BI
- Jupyter Notebook
- Visual Studio Code

## 4. Dataset Structure

- Raw Data: CSV and JSON files (100,000 products in three files).
- Cleaned Data: CSV files in `data/cleaned`.

## 5. Analysis Performed

The Python analysis covers 17 questions across:

- Product and Category Analysis
- Pricing and Discount Analysis
- Customer Rating and Review Analysis
- Seller Analysis

## 6. MySQL Database and SQL Queries

The project uses a MySQL database named `flipkart_db` containing four tables:

1. `flipkart_other_products` – Product details, pricing and ratings.
2. `category_catalog` – Product categories, brands and product URLs.
3. `seller_performance` – Seller-wise product performance.
4. `seller_summary` – Aggregated seller ratings and reviews.

The `sql/schema.sql` file contains the database and table creation scripts.

The `sql/queries.sql` file contains 15 SQL queries covering aggregation, filtering, grouping, subqueries, joins, UNION ALL and views.

## 7. Streamlit App

A multi-page app connected to MySQL, with four pages: Dashboard, Data Explorer, CRUD Operations and SQL Query Explorer.

## 8. Power BI Dashboard

The Power BI report contains three pages:

1. Overview
2. Pricing and Discount
3. Sellers

## 9. How to Run

1. Install the libraries: `pip install -r requirements.txt`
2. Create the database and tables by running `sql/schema.sql` in MySQL.
3. Load the cleaned data into MySQL from the notebook.
4. Create `.streamlit/secrets.toml` with your MySQL details.
5. Start the app: `python -m streamlit run app.py`

## 10. Key Findings

- Electronics holds about 60% of all products.
- Prices and discounts are almost the same in every category (average discount 48.9%).
- The average rating is 3.99, and ratings do not affect the number of reviews.
- About 70% of products are in stock, 20% limited and 10% out of stock.

## 11. Project Outcome

The project transforms raw Flipkart product data into meaningful insights that support business understanding and data-driven decision-making.