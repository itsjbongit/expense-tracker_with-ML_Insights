from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
import psycopg
from auth import hash_password, verify_password, create_access_token, get_current_user, DATABASE_URL

app = FastAPI(title="Expense tracker")

class SignupIn(BaseModel):
    email: str
    username: str
    password: str

class LoginIn(BaseModel):
    email: str
    password: str

@app.post("/signup")
def signup(user: SignupIn):
    conn = psycopg.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE email = %s OR username = %s", (user.email, user.username))
            if cur.fetchone():
                raise HTTPException(status_code=400, detail="Email or username already exists")
            cur.execute(
                "INSERT INTO users (email, username, hashed_password) VALUES (%s, %s, %s) RETURNING id, email, username",
                (user.email, user.username, hash_password(user.password)),
            )
            row = cur.fetchone()
            conn.commit()
    finally:
        conn.close()
    return {"id": row[0], "email": row[1], "username": row[2], "message": "User created"}

@app.post("/login")
def login(user: LoginIn):
    conn = psycopg.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, email, username, hashed_password FROM users WHERE email = %s", (user.email,))
            row = cur.fetchone()
    finally:
        conn.close()
    if not row or not verify_password(user.password, row[3]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(subject=row[1])
    return {"access_token": token, "token_type": "bearer"}

@app.get("/users/me")
def read_current_user(current_user: dict = Depends(get_current_user)):
    return current_user