from datetime import date

from pydantic import BaseModel


class YearResponse(BaseModel):
    year: int
    days: list[date]
    recorded: int
    current_streak: int
    best_streak: int
    percent: int | None
