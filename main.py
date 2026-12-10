"""FastAPI CRUD REST API for employee management."""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="Employee Management API",
    description="A CRUD REST API for managing employees.",
    version="1.0.0",
)


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Ada Lovelace"])
    email: EmailStr = Field(..., examples=["ada@example.com"])
    department: str = Field(..., min_length=1, max_length=100, examples=["Engineering"])
    age: int = Field(..., ge=18, le=100, examples=[30])
    salary: float = Field(..., gt=0, examples=[75000.0])


class EmployeeCreate(EmployeeBase):
    pass


class Employee(EmployeeBase):
    id: int


# In-memory store: {id: Employee}
employees_db: dict[int, Employee] = {}


def _next_id() -> int:
    return max(employees_db.keys(), default=0) + 1


def _get_employee_or_404(employee_id: int) -> Employee:
    employee = employees_db.get(employee_id)
    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id {employee_id} not found",
        )
    return employee


def _check_email_unique(email: str, exclude_id: int | None = None) -> None:
    for emp in employees_db.values():
        if emp.email == email and emp.id != exclude_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"An employee with email {email} already exists",
            )


@app.post("/employees/", response_model=Employee, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate) -> Employee:
    """Add a new employee."""
    _check_email_unique(employee.email)
    new_employee = Employee(id=_next_id(), **employee.model_dump())
    employees_db[new_employee.id] = new_employee
    return new_employee


@app.get("/employees/", response_model=list[Employee])
def list_employees() -> list[Employee]:
    """Retrieve all employees."""
    return list(employees_db.values())


@app.get("/employees/{employee_id}", response_model=Employee)
def get_employee(employee_id: int) -> Employee:
    """Retrieve a single employee by id."""
    return _get_employee_or_404(employee_id)


@app.put("/employees/{employee_id}", response_model=Employee)
def update_employee(employee_id: int, employee: EmployeeCreate) -> Employee:
    """Update an existing employee's information."""
    _get_employee_or_404(employee_id)
    _check_email_unique(employee.email, exclude_id=employee_id)
    updated = Employee(id=employee_id, **employee.model_dump())
    employees_db[employee_id] = updated
    return updated


@app.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: int) -> None:
    """Delete an employee."""
    _get_employee_or_404(employee_id)
    del employees_db[employee_id]
