from sqlmodel import SQLModel, Field, create_engine, Session
from typing import Optional
from datetime import datetime


class WaterIntake(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    userId: str = Field(index=True)
    intake_ml: int = Field(index=True)
    date: str = Field(index=True)
    

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sqlite_file_name = os.path.join(BASE_DIR, "water_app.db")
sqlite_url = f"sqlite:///{sqlite_file_name}"

# The connect_args={"check_same_thread": False} is needed only for SQLite
engine = create_engine(sqlite_url, echo=True, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def log_intake(user_id: str, amount_ml: int):
    date_today = datetime.today().strftime("%Y-%m-%d")
    with Session(engine) as session:
        new_intake = WaterIntake(userId=user_id, intake_ml=amount_ml, date=date_today)
        session.add(new_intake)
        session.commit()

def get_intake_history(userId: str):
    with Session(engine) as session:
        entries = session.query(WaterIntake).filter(WaterIntake.userId == userId).all()
        return entries

# create_db_and_tables()