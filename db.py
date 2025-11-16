from sqlmodel import SQLModel, create_engine, Session
from typing import Generator, Annotated
from fastapi import Depends

Base = SQLModel
engine = create_engine("sqlite:///database.db")


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


SessionInjector = Annotated[Session, Depends(get_db)]
