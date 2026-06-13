from datetime import date
from urllib.parse import quote

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.employee_service import (
    EmployeeServiceError,
    create_employee,
    delete_employee,
    get_employee,
    list_employees,
    update_employee,
)
from app.views.auth import LoginRequiredError, require_login


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def _redirect_with_message(key: str, value: str) -> RedirectResponse:
    return RedirectResponse(url=f"/employees?{key}={quote(value)}", status_code=303)


@router.get("/employees")
def employees_page(
    request: Request,
    edit_id: int | None = None,
    message: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    try:
        username = require_login(request)
    except LoginRequiredError:
        return RedirectResponse(url="/login", status_code=303)

    edit_employee = get_employee(db, edit_id) if edit_id else None
    return templates.TemplateResponse(
        request,
        "employees.html",
        {
            "username": username,
            "employees": list_employees(db),
            "edit_employee": edit_employee,
            "message": message,
            "error": error,
        },
    )


@router.post("/employees")
def create_employee_action(
    name: str = Form(...),
    employee_no: str = Form(...),
    department: str = Form(...),
    hire_date: date = Form(...),
    status: str = Form("在职"),
    db: Session = Depends(get_db),
):
    try:
        create_employee(db, name, employee_no, department, hire_date, status)
        return _redirect_with_message("message", "员工已新增")
    except EmployeeServiceError as exc:
        return _redirect_with_message("error", str(exc))


@router.post("/employees/{employee_id}/edit")
def update_employee_action(
    employee_id: int,
    name: str = Form(...),
    employee_no: str = Form(...),
    department: str = Form(...),
    hire_date: date = Form(...),
    status: str = Form("在职"),
    db: Session = Depends(get_db),
):
    try:
        update_employee(
            db, employee_id, name, employee_no, department, hire_date, status
        )
        return _redirect_with_message("message", "员工已更新")
    except EmployeeServiceError as exc:
        return _redirect_with_message("error", str(exc))


@router.post("/employees/{employee_id}/delete")
def delete_employee_action(employee_id: int, db: Session = Depends(get_db)):
    try:
        delete_employee(db, employee_id)
        return _redirect_with_message("message", "员工已删除")
    except EmployeeServiceError as exc:
        return _redirect_with_message("error", str(exc))
