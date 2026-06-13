import calendar
from datetime import date, datetime, time

from sqlalchemy import Select, and_, func, select
from sqlalchemy.orm import Session

from app.core.config import LATE_TIME
from app.models.attendance import AttendanceRecord
from app.models.employee import Employee


class AttendanceServiceError(ValueError):
    pass


def check_in(
    db: Session, employee_id: int, check_time: datetime | None = None
) -> AttendanceRecord:
    check_time = check_time or datetime.now()
    employee = _require_active_employee(db, employee_id)
    work_date = check_time.date()
    existing = get_record_by_employee_date(db, employee.id, work_date)
    if existing:
        raise AttendanceServiceError("今天已经上班打卡")

    record = AttendanceRecord(
        employee_id=employee.id,
        work_date=work_date,
        check_in_time=check_time,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def check_out(
    db: Session, employee_id: int, check_time: datetime | None = None
) -> AttendanceRecord:
    check_time = check_time or datetime.now()
    employee = _require_active_employee(db, employee_id)
    record = get_record_by_employee_date(db, employee.id, check_time.date())
    if not record:
        raise AttendanceServiceError("请先完成上班打卡")
    if record.check_out_time:
        raise AttendanceServiceError("今天已经下班打卡")
    if check_time < record.check_in_time:
        raise AttendanceServiceError("下班时间不能早于上班时间")

    record.check_out_time = check_time
    db.commit()
    db.refresh(record)
    return record


def get_record_by_employee_date(
    db: Session, employee_id: int, work_date: date
) -> AttendanceRecord | None:
    return db.scalar(
        select(AttendanceRecord).where(
            AttendanceRecord.employee_id == employee_id,
            AttendanceRecord.work_date == work_date,
        )
    )


def list_records(
    db: Session, employee_id: int | None = None, work_date: date | None = None
) -> list[AttendanceRecord]:
    statement: Select[tuple[AttendanceRecord]] = (
        select(AttendanceRecord)
        .join(AttendanceRecord.employee)
        .order_by(AttendanceRecord.work_date.desc(), AttendanceRecord.id.desc())
    )
    if employee_id:
        statement = statement.where(AttendanceRecord.employee_id == employee_id)
    if work_date:
        statement = statement.where(AttendanceRecord.work_date == work_date)
    return list(db.scalars(statement))


def get_dashboard_summary(db: Session) -> dict[str, int]:
    today = date.today()
    total_employees = db.scalar(select(func.count(Employee.id))) or 0
    active_employees = (
        db.scalar(select(func.count(Employee.id)).where(Employee.status == "在职")) or 0
    )
    today_records = (
        db.scalar(
            select(func.count(AttendanceRecord.id)).where(
                AttendanceRecord.work_date == today
            )
        )
        or 0
    )
    late_count = len(
        [
            record
            for record in list_records(db, work_date=today)
            if is_late(record.check_in_time)
        ]
    )
    return {
        "total_employees": total_employees,
        "active_employees": active_employees,
        "today_records": today_records,
        "late_count": late_count,
    }


def monthly_report(db: Session, year: int, month: int) -> list[dict[str, int | str]]:
    start_date = date(year, month, 1)
    end_date = date(year, month, calendar.monthrange(year, month)[1])
    employees = list_employees_for_report(db)
    result = []

    for employee in employees:
        effective_start = max(start_date, employee.hire_date)
        expected_days = count_weekdays(effective_start, end_date)
        records = list(
            db.scalars(
                select(AttendanceRecord).where(
                    and_(
                        AttendanceRecord.employee_id == employee.id,
                        AttendanceRecord.work_date >= start_date,
                        AttendanceRecord.work_date <= end_date,
                    )
                )
            )
        )
        attendance_days = len(records)
        late_count = len(
            [record for record in records if is_late(record.check_in_time)]
        )
        absence_days = max(expected_days - attendance_days, 0)
        result.append(
            {
                "employee_name": employee.name,
                "employee_no": employee.employee_no,
                "department": employee.department,
                "attendance_days": attendance_days,
                "late_count": late_count,
                "absence_days": absence_days,
            }
        )

    return result


def count_weekdays(start_date: date, end_date: date) -> int:
    if start_date > end_date:
        return 0
    days = 0
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:
            days += 1
        current = date.fromordinal(current.toordinal() + 1)
    return days


def is_late(check_in_time: datetime) -> bool:
    late_hour, late_minute = [int(part) for part in LATE_TIME.split(":")]
    return check_in_time.time() > time(late_hour, late_minute)


def list_employees_for_report(db: Session) -> list[Employee]:
    return list(db.scalars(select(Employee).order_by(Employee.employee_no.asc())))


def _require_active_employee(db: Session, employee_id: int) -> Employee:
    employee = db.get(Employee, employee_id)
    if not employee:
        raise AttendanceServiceError("员工不存在")
    if employee.status != "在职":
        raise AttendanceServiceError("离职员工不能打卡")
    return employee
