from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import YearResponse

router = APIRouter(prefix="/api")


def _year_response(db: Session, year: int, today: date) -> YearResponse:
    year_days = crud.get_year_days(db, year)
    all_days = crud.get_all_days(db)
    return YearResponse(
        year=year,
        days=year_days,
        recorded=len(year_days),
        current_streak=crud.current_streak(all_days, today),
        best_streak=crud.best_streak(all_days),
        percent=crud.year_percent(len(year_days), year, today),
    )


@router.get("/years/{year}", response_model=YearResponse)
def get_year(
    year: int,
    today: date | None = Query(None, description="Caller's local date; defaults to server UTC date"),
    db: Session = Depends(get_db),
) -> YearResponse:
    return _year_response(db, year, today or date.today())


@router.post("/entries/{day}/toggle", response_model=YearResponse)
def toggle_entry(
    day: date,
    today: date | None = Query(None, description="Caller's local date; defaults to server UTC date"),
    db: Session = Depends(get_db),
) -> YearResponse:
    effective_today = today or date.today()
    if day > effective_today:
        raise HTTPException(status_code=400, detail="Cannot record a future day")
    crud.toggle_day(db, day)
    return _year_response(db, day.year, effective_today)
