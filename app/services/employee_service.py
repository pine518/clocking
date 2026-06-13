from datetime import date

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.attendance import AttendanceRecord
from app.models.employee import Employee


class EmployeeServiceError(ValueError):
    pass


def list_employees(db: Session, include_inactive: bool = True) -> list[Employee]:
    statement: Select[tuple[Employee]] = select(Employee).order_by(Employee.id.desc())
    if not include_inactive:
        statement = statement.where(Employee.status == "在职")
    return list(db.scalars(statement))


def get_employee(db: Session, employee_id: int) -> Employee | None:
    return db.get(Employee, employee_id)


def create_employee(
    db: Session,
    name: str,
    employee_no: str,
    department: str,
    hire_date: date,
    status: str,
) -> Employee:
    if _employee_no_exists(db, employee_no):
        raise EmployeeServiceError("工号已存在")

    employee = Employee(
        name=name.strip(),
        employee_no=employee_no.strip(),
        department=department.strip(),
        hire_date=hire_date,
        status=status,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee


def update_employee(
    db: Session,
    employee_id: int,
    name: str,
    employee_no: str,
    department: str,
    hire_date: date,
    status: str,
) -> Employee:
    employee = db.get(Employee, employee_id)
    if not employee:
        raise EmployeeServiceError("员工不存在")
    if _employee_no_exists(db, employee_no, exclude_id=employee_id):
        raise EmployeeServiceError("工号已存在")

    employee.name = name.strip()
    employee.employee_no = employee_no.strip()
    employee.department = department.strip()
    employee.hire_date = hire_date
    employee.status = status
    db.commit()
    db.refresh(employee)
    return employee


def delete_employee(db: Session, employee_id: int) -> None:
    employee = db.get(Employee, employee_id)
    if not employee:
        raise EmployeeServiceError("员工不存在")

    record_count = db.scalar(
        select(func.count(AttendanceRecord.id)).where(
            AttendanceRecord.employee_id == employee_id
        )
    )
    if record_count:
        raise EmployeeServiceError("该员工已有考勤记录，不能删除")

    db.delete(employee)
    db.commit()


def _employee_no_exists(
    db: Session, employee_no: str, exclude_id: int | None = None
) -> bool:
    statement = select(Employee).where(Employee.employee_no == employee_no.strip())
    if exclude_id is not None:
        statement = statement.where(Employee.id != exclude_id)
    return db.scalar(statement) is not None
