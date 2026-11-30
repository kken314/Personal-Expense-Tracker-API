from fastapi import FastAPI
from app import models
from app.database import engine
from app.routers import categories, expenses, users, auth

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(users.router)
app.include_router(expenses.router)
app.include_router(categories.router)
app.include_router(auth.router)

