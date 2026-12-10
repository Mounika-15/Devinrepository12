"""Streamlit UI for the Employee Management API.

Run the FastAPI backend first (uvicorn main:app), then:
    streamlit run streamlit_app.py
"""

import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Employee Management", page_icon="👥", layout="wide")
st.title("👥 Employee Management")


def api_error(response: requests.Response) -> None:
    try:
        detail = response.json().get("detail", response.text)
    except requests.JSONDecodeError:
        detail = response.text
    st.error(f"API error {response.status_code}: {detail}")


def fetch_employees() -> list[dict]:
    try:
        response = requests.get(f"{API_URL}/employees/", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the API at {API_URL}: {exc}")
        return []


def employee_form(key_prefix: str, defaults: dict | None = None) -> dict:
    defaults = defaults or {}
    return {
        "name": st.text_input("Name", value=defaults.get("name", ""), key=f"{key_prefix}_name"),
        "email": st.text_input("Email", value=defaults.get("email", ""), key=f"{key_prefix}_email"),
        "department": st.text_input(
            "Department", value=defaults.get("department", ""), key=f"{key_prefix}_dept"
        ),
        "age": st.number_input(
            "Age", min_value=18, max_value=100, value=defaults.get("age", 30), key=f"{key_prefix}_age"
        ),
        "salary": st.number_input(
            "Salary",
            min_value=0.0,
            value=float(defaults.get("salary", 50000.0)),
            step=1000.0,
            key=f"{key_prefix}_salary",
        ),
    }


tab_list, tab_add, tab_edit, tab_delete = st.tabs(
    ["📋 Employees", "➕ Add", "✏️ Update", "🗑️ Delete"]
)

with tab_list:
    st.subheader("All employees")
    if st.button("Refresh", key="refresh"):
        st.rerun()
    employees = fetch_employees()
    if employees:
        st.dataframe(employees, use_container_width=True, hide_index=True)
    else:
        st.info("No employees found.")

with tab_add:
    st.subheader("Add a new employee")
    with st.form("add_form"):
        payload = employee_form("add")
        if st.form_submit_button("Add employee"):
            response = requests.post(f"{API_URL}/employees/", json=payload, timeout=5)
            if response.status_code == 201:
                st.success(f"Added employee #{response.json()['id']}: {response.json()['name']}")
            else:
                api_error(response)

with tab_edit:
    st.subheader("Update an employee")
    employees = fetch_employees()
    if employees:
        options = {f"#{e['id']} — {e['name']}": e for e in employees}
        selected = st.selectbox("Select employee", list(options), key="edit_select")
        employee = options[selected]
        with st.form("edit_form"):
            payload = employee_form("edit", employee)
            if st.form_submit_button("Update employee"):
                response = requests.put(
                    f"{API_URL}/employees/{employee['id']}", json=payload, timeout=5
                )
                if response.status_code == 200:
                    st.success(f"Updated employee #{employee['id']}")
                else:
                    api_error(response)
    else:
        st.info("No employees to update.")

with tab_delete:
    st.subheader("Delete an employee")
    employees = fetch_employees()
    if employees:
        options = {f"#{e['id']} — {e['name']}": e["id"] for e in employees}
        selected = st.selectbox("Select employee", list(options), key="delete_select")
        if st.button("Delete", type="primary", key="delete_btn"):
            response = requests.delete(f"{API_URL}/employees/{options[selected]}", timeout=5)
            if response.status_code == 204:
                st.success("Employee deleted.")
            else:
                api_error(response)
    else:
        st.info("No employees to delete.")
