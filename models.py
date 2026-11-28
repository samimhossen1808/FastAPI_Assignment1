from typing import Literal
from pydantic import BaseModel, Field
from sqlalchemy import Column, Float, Integer, String
from database import Base

GenreType = Literal["action", "comedy", "drama", "thriller"]


class Movies(Base):
    __tablename__ = "movies"

    movie_id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    director = Column(String, nullable=False)
    genre = Column(String, nullable=False)
    duration = Column(Integer, nullable=False)
    rating = Column(Float, nullable=False)


class MovieCreate(BaseModel):
    movie_id: int
    title: str = Field(min_length=1)
    director: str = Field(min_length=1)
    genre: GenreType
    duration: int = Field(gt=0)
    rating: float = Field(gt=0, le=5)


class MovieUpdate(BaseModel):
    title: str = Field(min_length=1)
    director: str = Field(min_length=1)
    genre: GenreType
    duration: int = Field(gt=0)
    rating: float = Field(gt=0, le=5)