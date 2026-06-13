from datetime import date

from pydantic import BaseModel


class AttendanceFilter(BaseModel):
    employee_id: int | None = None
    work_date: date | None = None
