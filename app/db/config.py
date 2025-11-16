from typing import Annotated
from fastapi import Depends
from sqlmodel import create_engine, Session, SQLModel
from os import path





BASE_DIR = path.dirname(path.dirname(path.dirname(path.abspath(__file__))))

DB_PATH = path.join(BASE_DIR, "sqlite.db")

DATABASE_URL = f"sqlite:///{DB_PATH}"


engine = create_engine(DATABASE_URL, echo=True)

# CREATE TABLES 
def create_tables():
    SQLModel.metadata.create_all(engine)

def get_db():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_db)]

