from sqlalchemy import Date
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PracticeEntry(Base):
    """A single calendar day on which the 2-to-4-hour Logic Pro session happened.

    Presence of a row for a date means that day is checked off; there is no
    separate boolean column, so unchecking a day just deletes its row.
    """

    __tablename__ = "practice_entries"

    date: Mapped[Date] = mapped_column(Date, primary_key=True)
