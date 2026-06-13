from datetime import date, datetime
from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.attendance_service import (
    AttendanceServiceError,
    check_in,
    check_out,
    list_records,
    monthly_report,
)
from app.services.employee_service import list_employees
from app.views.auth import LoginRequiredError, require_login


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _redirect_with_message(key: str, value: str) -> RedirectResponse:
    return RedirectResponse(
        url=f"/attendance/checkin?{key}={quote(value)}", status_code=303
    )


@router.get("/attendance/checkin")
def checkin_page(
    request: Request,
    message: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    try:
        username = require_login(request)
    except LoginRequiredError:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request,
        "attendance.html",
        {
            "username": username,
            "mode": "checkin",
            "employees": list_employees(db, include_inactive=False),
            "message": message,
            "error": error,
        },
    )


@router.post("/attendance/checkin")
def check_in_action(employee_id: int = Form(...), db: Session = Depends(get_db)):
    try:
        check_in(db, employee_id)
        return _redirect_with_message("message", "上班打卡成功")
    except AttendanceServiceError as exc:
        return _redirect_with_message("error", str(exc))


@router.post("/attendance/checkout")
def check_out_action(employee_id: int = Form(...), db: Session = Depends(get_db)):
    try:
        check_out(db, employee_id)
        return _redirect_with_message("message", "下班打卡成功")
    except AttendanceServiceError as exc:
        return _redirect_with_message("error", str(exc))


@router.get("/attendance/history")
def history_page(
    request: Request,
    employee_id: int | None = None,
    work_date: date | None = None,
    db: Session = Depends(get_db),
):
    try:
        username = require_login(request)
    except LoginRequiredError:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request,
        "attendance.html",
        {
            "username": username,
            "mode": "history",
            "employees": list_employees(db),
            "records": list_records(db, employee_id, work_date),
            "selected_employee_id": employee_id,
            "selected_work_date": work_date,
        },
    )


@router.get("/report/monthly")
def monthly_page(
    request: Request,
    year: int | None = None,
    month: int | None = None,
    db: Session = Depends(get_db),
):
    try:
        username = require_login(request)
    except LoginRequiredError:
        return RedirectResponse(url="/login", status_code=303)

    now = datetime.now()
    report_year = year or now.year
    report_month = month or now.month
    return templates.TemplateResponse(
        request,
        "attendance.html",
        {
            "username": username,
            "mode": "monthly",
            "year": report_year,
            "month": report_month,
            "monthly_rows": monthly_report(db, report_year, report_month),
        },
    )
