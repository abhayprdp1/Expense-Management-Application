# Expense Management API

This repository contains a FastAPI-based expense management application built with SQLite.

## Features

- Create expenses
- List all expenses
- Filter expenses by month, week, day, and category
- View total expense, salary, and remaining amount
- Automatic OpenAPI/Swagger docs from FastAPI

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API Endpoints

- `POST /expenses/`
- `GET /expenses/`
- `GET /expenses/month/{year}/{month}/`
- `GET /expenses/week/{year}/{week}/`
- `GET /expenses/day/{year}/{month}/{day}/`
- `GET /expenses/category/{category}/`
- `GET /totals/`

## Swagger Docs

Open:

```text
http://127.0.0.1:8000/docs
```
