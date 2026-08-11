
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExpenseBase(BaseModel):
    name: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: str = Field(..., min_length=1)

    @field_validator("name", "category")
    @classmethod
    def clean_strings(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("value cannot be empty")
        return value


class ExpenseCreate(ExpenseBase):
    """Payload used to create a new expense."""


class Expense(ExpenseBase):
    """Expense response model."""

    expense_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
