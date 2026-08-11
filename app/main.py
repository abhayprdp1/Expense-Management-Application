import os
from datetime import datetime, timedelta

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Expense
from app.schemas import Expense as ExpenseSchema
from app.schemas import ExpenseCreate

app = FastAPI(
    title="Expense Management API",
    description="Track expenses and summarize total spending.",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Expense Management API"}


@app.post("/expenses/", response_model=ExpenseSchema)
def create_expense(expense: ExpenseCreate, db: Session = Depends(get_db)):
    """Create a new expense and return the saved record."""
    db_expense = Expense(**expense.model_dump())
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


@app.get("/expenses/", response_model=list[ExpenseSchema])
def list_expenses(db: Session = Depends(get_db)):
    """Return all expenses sorted by newest first."""
    return db.query(Expense).order_by(Expense.created_at.desc()).all()


@app.get("/expenses/month/{year}/{month}/", response_model=list[ExpenseSchema])
def get_expenses_by_month(year: int, month: int, db: Session = Depends(get_db)):
    """Get all expenses for a specific month."""
    if not 1 <= month <= 12:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12.")

    start = datetime(year, month, 1)
    if month == 12:
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month + 1, 1)

    return (
        db.query(Expense)
        .filter(Expense.created_at >= start, Expense.created_at < end)
        .order_by(Expense.created_at.desc())
        .all()
    )


@app.get("/expenses/day/{year}/{month}/{day}/", response_model=list[ExpenseSchema])
def get_expenses_by_day(year: int, month: int, day: int, db: Session = Depends(get_db)):
    """Get expenses for one calendar day."""
    try:
        start = datetime(year, month, day)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid date values provided.") from exc

    end = start + timedelta(days=1)
    return (
        db.query(Expense)
        .filter(Expense.created_at >= start, Expense.created_at < end)
        .order_by(Expense.created_at.desc())
        .all()
    )


@app.get("/expenses/week/{year}/{week}/", response_model=list[ExpenseSchema])
def get_expenses_by_week(year: int, week: int, db: Session = Depends(get_db)):
    """Get expenses for a specific ISO week."""
    try:
        start_date = datetime.strptime(f"{year}-W{week}-1", "%G-W%V-%u").date()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid ISO week value.") from exc

    start = datetime.combine(start_date, datetime.min.time())
    end = start + timedelta(days=7)
    return (
        db.query(Expense)
        .filter(Expense.created_at >= start, Expense.created_at < end)
        .order_by(Expense.created_at.desc())
        .all()
    )


@app.get("/expenses/category/{category}/", response_model=list[ExpenseSchema])
def get_expenses_by_category(category: str, db: Session = Depends(get_db)):
    """Get all expenses for a specific category."""
    normalized = category.strip()
    if not normalized:
        raise HTTPException(status_code=400, detail="Category cannot be empty.")

    return (
        db.query(Expense)
        .filter(Expense.category.ilike(normalized))
        .order_by(Expense.created_at.desc())
        .all()
    )


@app.get("/totals/")
def get_totals(db: Session = Depends(get_db)):
    """Return total spending, salary, and remaining amount."""
    total_expense = (
        db.query(func.coalesce(func.sum(Expense.amount), 0.0)).scalar() or 0.0
    )
    total_salary = float(os.getenv("TOTAL_SALARY", "5000.0"))
    remaining_amount = total_salary - float(total_expense)

    return {
        "total_expense": float(total_expense),
        "total_salary": total_salary,
        "remaining_amount": remaining_amount,
    }
