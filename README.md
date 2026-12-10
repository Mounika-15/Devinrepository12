# Employee Management API

A CRUD REST API built with FastAPI and Pydantic validation.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```bash
.venv/bin/uvicorn main:app --reload
```

Interactive API documentation is auto-generated at `http://127.0.0.1:8000/docs`
(Swagger UI) and `http://127.0.0.1:8000/redoc` (ReDoc).

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/employees/` | Add a new employee (201) |
| GET | `/employees/` | List all employees |
| GET | `/employees/{id}` | Retrieve an employee (404 if missing) |
| PUT | `/employees/{id}` | Update an employee (404 if missing, 409 on duplicate email) |
| DELETE | `/employees/{id}` | Delete an employee (204) |

## Streamlit UI

With the API running, start the frontend:

```bash
.venv/bin/streamlit run streamlit_app.py
```

Opens at `http://127.0.0.1:8501` with tabs to list, add, update, and delete employees.

## Tests

```bash
.venv/bin/pytest -v
```
