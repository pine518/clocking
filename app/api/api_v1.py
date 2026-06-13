from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.attendance_service import list_records, monthly_report
from app.services.employee_service import list_employees


router = APIRouter(prefix="/api/v1", tags=["api-v1"])


def success(message: str, data):
    return {"success": True, "message": message, "data": data}


@router.get("/employees")
def employees(db: Session = Depends(get_db)):
    rows = [
        {
            "id": employee.id,
            "name": employee.name,
            "employee_no": employee.employee_no,
            "department": employee.department,
            "hire_date": employee.hire_date.isoformat(),
            "status": employee.status,
        }
        for employee in list_employees(db)
    ]
    return success("操作成功", rows)


@router.get("/attendance")
def attendance_records(
    employee_id: int | None = None,
    work_date: date | None = None,
    db: Session = Depends(get_db),
):
    rows = [
        {
            "employee_name": record.employee.name,
            "employee_no": record.employee.employee_no,
            "work_date": record.work_date.isoformat(),
            "check_in_time": record.check_in_time.strftime("%H:%M:%S"),
            "check_out_time": record.check_out_time.strftime("%H:%M:%S")
            if record.check_out_time
            else None,
        }
        for record in list_records(db, employee_id, work_date)
    ]
    return success("操作成功", rows)


@router.get("/report/monthly")
def report_monthly(year: int, month: int, db: Session = Depends(get_db)):
    return success("操作成功", monthly_report(db, year, month))
