from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from sqlmodel import Session, select

from database import create_db_and_tables, get_session
from models import Expense


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()  # runs once when the server starts
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Expense tracker is alive"}


@app.post("/expenses", response_model=Expense)
def add_expense(expense: Expense, session: Session = Depends(get_session)):
    session.add(expense)
    session.commit()
    session.refresh(expense)
    return expense


@app.get("/expenses")
def list_expenses(session: Session = Depends(get_session)):
    return session.exec(select(Expense)).all()