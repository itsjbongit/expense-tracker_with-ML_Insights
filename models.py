from datetime import date
from typing import Optional
from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str


class Expense(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    amount: float
    category: str
    description: str = ""
    expense_date: date = Field(default_factory=date.today)
    user_id: int = Field(foreign_key="user.id", index=True)


class UserCreate(SQLModel):
    email: str
    password: str = Field(min_length=8)


class ExpenseCreate(SQLModel):
    amount: float
    category: str
    description: str = ""
    expense_date: date = Field(default_factory=date.today)