# 🗄️ SQL Query Helper

### A Practical SQL Workspace for Data Analysts

SQL Query Helper is a Python-based application built with Streamlit that provides an interactive workspace for working with datasets and executing SQL queries.

It allows users to upload CSV and Excel files, import datasets into an SQLite database, execute read-only SQL queries, explore database schemas, profile datasets, and export query results.

## 🚀 Features

- **Dataset Upload:** Upload CSV and Excel files.
- **SQLite Integration:** Import datasets into an SQLite database.
- **SQL Query Editor:** Execute SELECT and WITH queries.
- **Query Results:** View query results in an interactive table.
- **Data Export:** Download query results in CSV and Excel formats.
- **Schema Explorer:** Explore database tables, columns, data types, primary keys, and NOT NULL constraints.
- **Data Profiler:** Analyze missing values, unique values, duplicate rows, and numerical statistics with charts.
- **Saved Queries:** Save, load, execute, and delete SQL queries.
- **Query History:** Track successful and failed queries, execution times, and timestamps.
- **Read-Only Query Execution:** Restrict database operations to read-only queries.

## 🛠️ Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- SQLParse
- OpenPyXL
- Pytest

## 📁 Project Structure

```text
SQL-Query-Helper/
│
├── data/
├── outputs/
├── src/
│   ├── database.py
│   ├── dataset_manager.py
│   ├── query_engine.py
│   ├── schema_manager.py
│   ├── data_profiler.py
│   ├── export_manager.py
│   ├── saved_query_manager.py
│   └── history_manager.py
│
├── tests/
├── .streamlit/
│   └── config.toml
│
├── app.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SQL-Query-Helper
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows:**

```powershell
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧪 Running Tests

Run the automated test suite using:

```bash
python -m pytest tests/ -v
```

**Current test results:** 60 tests passed.

## 🎯 Project Objective

The objective of this project is to build a practical SQL workspace that helps data analysts interact with datasets, practice SQL queries, understand data quality, and manage query workflows through a simple interface.

## 👨‍💻 Author

**Om Vijay Mahajan**

Aspiring Data Analyst | Python | SQL | Excel | Power BI

---

⭐ If you find this project useful, consider giving it a star!