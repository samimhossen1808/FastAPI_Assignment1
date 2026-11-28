from typing import Annotated, Literal
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import models
from database import SessionLocal, engine
from models import MovieCreate, Movies, MovieUpdate

app = FastAPI(title="Movie Collection API")

models.Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


def serialize_movie(movie: Movies) -> dict:
    return {
        "movie_id": movie.movie_id,
        "title": movie.title,
        "director": movie.director,
        "genre": movie.genre,
        "duration": movie.duration,
        "rating": movie.rating,
    }


# 1. GET /movies
@app.get("/movies")
def get_all_movies(db: db_dependency):
    movies = db.query(Movies).all()
    return [serialize_movie(movie) for movie in movies]


# 6. GET /movies/sort
@app.get("/movies/sort")
def sort_movies(
    db: db_dependency,
    sort_by: Annotated[Literal["duration", "rating"], Query()] = "rating",
    order: Annotated[Literal["asc", "desc"], Query()] = "desc",
):
    sort_column = Movies.rating if sort_by == "rating" else Movies.duration
    ordered_column = sort_column.asc() if order == "asc" else sort_column.desc()

    movies = db.query(Movies).order_by(ordered_column).all()
    return [serialize_movie(movie) for movie in movies]


# 2. GET /movies/{movie_id}
@app.get("/movies/{movie_id}")
def get_movie_by_id(db: db_dependency, movie_id: int):
    movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(
            status_code=404, detail=f"Movie with id {movie_id} not found"
        )
    return serialize_movie(movie)


# 3. POST /create_movies
@app.post("/create_movies")
def create_movie(db: db_dependency, new_movie: MovieCreate):
    existing_movie = (
        db.query(Movies).filter(Movies.movie_id == new_movie.movie_id).first()
    )
    if existing_movie is not None:
        raise HTTPException(
            status_code=400,
            detail=f"Movie with id {new_movie.movie_id} already exists",
        )

    movie_record = Movies(**new_movie.model_dump())
    db.add(movie_record)
    db.commit()
    db.refresh(movie_record)

    return JSONResponse(status_code=201, content="Movie added Successfully")


# 4. PUT /movies/{movie_id}
@app.put("/movies/{movie_id}")
def update_movie(db: db_dependency, movie_id: int, updated_data: MovieUpdate):
    movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(
            status_code=404, detail=f"Movie with id {movie_id} not found"
        )

    for key, value in updated_data.model_dump().items():
        setattr(movie, key, value)

    db.commit()
    db.refresh(movie)

    return serialize_movie(movie)


# 5. DELETE /movies/{movie_id}
@app.delete("/movies/{movie_id}", status_code=200)
def delete_movie(db: db_dependency, movie_id: int):
    movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(
            status_code=404, detail=f"Movie with id {movie_id} not found"
        )

    db.delete(movie)
    db.commit()

    return JSONResponse (
        status_code = 200, content={"message": f"Movie with id {movie_id} deleted successfully",
        "movie_id": movie_id,}
    )
    
