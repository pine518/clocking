from datetime import date

from pydantic import BaseModel


class EmployeeInput(BaseModel):
    name: str
    employee_no: str
    department: str
    hire_date: date
    status: str = "在职"
