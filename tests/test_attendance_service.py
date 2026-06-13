from datetime import date, datetime

import pytest

from app.services.attendance_service import (
    AttendanceServiceError,
    check_in,
    check_out,
    monthly_report,
)
from app.services.employee_service import create_employee


def test_check_in_can_only_happen_once_per_day(db_session):
    employee = create_employee(db_session, "张三", "E001", "研发部", date(2026, 1, 1), "在职")

    check_in(db_session, employee.id, datetime(2026, 6, 1, 8, 55))

    with pytest.raises(AttendanceServiceError, match="已经上班打卡"):
        check_in(db_session, employee.id, datetime(2026, 6, 1, 9, 5))


def test_check_out_requires_check_in(db_session):
    employee = create_employee(db_session, "张三", "E001", "研发部", date(2026, 1, 1), "在职")

    with pytest.raises(AttendanceServiceError, match="请先完成上班打卡"):
        check_out(db_session, employee.id, datetime(2026, 6, 1, 18, 0))


def test_monthly_report_counts_attendance_late_and_absence(db_session):
    employee = create_employee(db_session, "张三", "E001", "研发部", date(2026, 6, 1), "在职")
    check_in(db_session, employee.id, datetime(2026, 6, 1, 9, 1))
    check_in(db_session, employee.id, datetime(2026, 6, 2, 8, 55))

    rows = monthly_report(db_session, 2026, 6)

    assert rows[0]["attendance_days"] == 2
    assert rows[0]["late_count"] == 1
    assert rows[0]["absence_days"] == 20
