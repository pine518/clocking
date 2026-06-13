from datetime import date, datetime

import pytest

from app.models.attendance import AttendanceRecord
from app.services.employee_service import (
    EmployeeServiceError,
    create_employee,
    delete_employee,
)


def test_create_employee_rejects_duplicate_employee_no(db_session):
    create_employee(db_session, "张三", "E001", "研发部", date(2026, 1, 1), "在职")

    with pytest.raises(EmployeeServiceError, match="工号已存在"):
        create_employee(db_session, "李四", "E001", "研发部", date(2026, 1, 2), "在职")


def test_delete_employee_with_attendance_record_is_blocked(db_session):
    employee = create_employee(db_session, "张三", "E001", "研发部", date(2026, 1, 1), "在职")
    db_session.add(
        AttendanceRecord(
            employee_id=employee.id,
            work_date=date(2026, 6, 1),
            check_in_time=datetime(2026, 6, 1, 8, 50),
        )
    )
    db_session.commit()

    with pytest.raises(EmployeeServiceError, match="不能删除"):
        delete_employee(db_session, employee.id)
