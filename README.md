# SQL Query Visualizer

A developer-focused educational tool that helps beginners **understand what SQL queries actually do internally**.

Instead of only showing query output, this project:

* executes SQL queries safely
* explains SQL clauses step-by-step
* visualizes table relationships and JOIN flow
* shows difficulty level and warnings
* supports dark mode, favorites, pagination, and CSV export

---

## 🚨 Problem Statement

Many SQL beginners can write simple queries but struggle to understand:

* how `JOIN` works
* when `WHERE` runs
* difference between `GROUP BY` and `HAVING`
* final result ordering with `ORDER BY`
* execution flow inside SQL engines

This project solves that by converting SQL queries into **visual and beginner-friendly explanations**.

---

## ✨ Features

### Core Features

* SQL query input UI
* Safe `SELECT` query execution
* SQL Server integration using `pyodbc`
* Result table rendering
* Pagination for large outputs
* CSV export

### Smart SQL Analysis

* Detects `SELECT`, `FROM`, `JOIN`, `WHERE`
* Detects `GROUP BY`, `HAVING`, `ORDER BY`
* SQL execution flow steps
* Clause-by-clause explanation
* Beginner / Technical / Interview explanation tabs
* Query difficulty meter
* Warning badges

### Visualization

* SVG relationship diagram
* table boxes with arrows
* JOIN labels
* schema overview
* alias detection

### UX Features

* dark / light mode toggle
* recent query history
* favorite queries
* reusable saved queries
* responsive premium UI

---

## 🛠 Tech Stack

### Backend

* Python
* Flask
* SQL Server
* pyodbc
* sqlparse

### Frontend

* HTML
* CSS
* JavaScript
* SVG
* Jinja2 templates

### Database

* SQL Server Express (`SQLEXPRESS`)

---

## 📁 Folder Structure

```text
sql-query-visualizer/
│
├── app.py
├── config.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── index.html
│   └── result.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
├── utils/
│   ├── db.py
│   ├── parser.py
│   ├── visualizer.py
│   └── explainer.py
│
└── database/
    └── setup.sql
```

---

## ⚙️ Setup Steps

### 1) Clone repository

```bash
git clone https://github.com/YOUR_USERNAME/sql-query-visualizer.git
cd sql-query-visualizer
```

### 2) Create virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

### 4) Update database config

Set your SQL Server details inside `utils/db.py`.

Example:

```python
SERVER = "localhost\\SQLEXPRESS"
DATABASE = "SqlVisualizerDB"
```

### 5) Run app

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## 🧪 Sample Queries

### Basic SELECT

```sql
SELECT * FROM employee;
```

### WHERE filter

```sql
SELECT name, salary
FROM employee
WHERE salary > 50000;
```

### JOIN query

```sql
SELECT e.name, d.dept_name
FROM employee e
JOIN department d ON e.dept_id = d.id;
```

### GROUP BY

```sql
SELECT d.dept_name, COUNT(e.id) AS total_employees
FROM department d
LEFT JOIN employee e ON d.id = e.dept_id
GROUP BY d.dept_name;
```

### HAVING + ORDER BY

```sql
SELECT d.dept_name, COUNT(e.id) AS total_employees
FROM department d
LEFT JOIN employee e ON d.id = e.dept_id
GROUP BY d.dept_name
HAVING COUNT(e.id) >= 1
ORDER BY total_employees DESC;
```

---

## 📸 Screenshots

* home page
* SVG relationship diagram
* result table with pagination
* dark mode UI
* favorites section
* smart explanation tabs

---

## 🚀 Future Improvements

* schema explorer
* result search and filtering
* compare two queries side-by-side
* cost estimation hints
* AI-generated optimization suggestions
* support for PostgreSQL / MySQL
