# Swastika Ghimire
# CIS261 – Week 9 Course Project Phase 4
# Add Basic Security to the Application
# ------------------------------------------------------------
# Part 1: Create user records in a pipe-delimited text file,
#         validate entries (unique UserID, Admin/User only),
#         and display all records from the file.
# Part 2: Define Login class, perform login from the file,
#         branch by Authorization: Admin (enter employees + report)
#         or User (report only). Report starts with signed-in user.

from dataclasses import dataclass
from typing import List, Dict, Tuple
import os
import sys

USERS_FILE = "user_logins.txt"  # Each line: user_id|password|authorization


# =========================
#   Data Classes
# =========================
@dataclass
class Login:
    UserID: str
    Password: str
    Authorization: str  # "Admin" or "User"


@dataclass
class Employee:
    emp_id: str
    name: str
    department: str
    salary: float


# =========================
#   File Helpers (Users)
# =========================
def ensure_users_file() -> None:
    """Create the users file if it doesn't exist."""
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as _:
            pass  # create empty file


def load_users() -> Dict[str, Tuple[str, str]]:
    """
    Load users from the file.
    Returns a dict mapping: user_id -> (password, authorization)
    """
    ensure_users_file()
    users: Dict[str, Tuple[str, str]] = {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) != 3:
                # skip malformed lines
                continue
            uid, pwd, auth = parts
            users[uid] = (pwd, auth)
    return users


def append_user_to_file(user_id: str, password: str, authorization: str) -> None:
    """Append a single user record to the file."""
    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{user_id}|{password}|{authorization}\n")


# =========================
#   Part 1 – New Application
# =========================
def part1_collect_users() -> None:
    """
    1) Open/prepare the text file
    2) Loop user input until 'End'
       - validate unique UserID
       - validate Authorization (Admin/User)
       - write pipe-delimited record to file
    3) Display all users from file
    """
    print("\n=== Part 1: Create User Records (type 'End' for UserID to stop) ===")
    users = load_users()

    while True:
        user_id = input("Enter UserID (or 'End' to stop): ").strip()
        if user_id.lower() == "end":
            break
        if user_id == "":
            print("  UserID cannot be empty.")
            continue
        if user_id in users:
            print("  That UserID already exists. Please enter a unique UserID.")
            continue

        password = input("Enter Password: ").strip()

        # Authorization validation – only Admin or User allowed
        while True:
            authorization = input("Enter Authorization (Admin/User): ").strip()
            if authorization.lower() in ("admin", "user"):
                authorization = "Admin" if authorization.lower() == "admin" else "User"
                break
            print("  Invalid. Please enter exactly Admin or User.")

        append_user_to_file(user_id, password, authorization)
        users[user_id] = (password, authorization)
        print(f"  Saved: {user_id}|***|{authorization}")

    # 3) Display all users from file
    print("\n=== Displaying All Users from File ===")
    display_all_users()


def display_all_users() -> None:
    """Open the file and display UserID, Password, Authorization for all users."""
    users = load_users()
    if not users:
        print("(No users found.)")
        return
    for i, (uid, (pwd, auth)) in enumerate(users.items(), start=1):
        print(f"{i}. UserID: {uid} | Password: {pwd} | Authorization: {auth}")


# =========================
#   Part 2 – Update Existing App
# =========================
def login_process() -> Login:
    """
    Open the file, read records to memory, prompt for UserID/Password.
    - If user not found -> message + exit
    - If password mismatch -> message + exit
    - On success -> return Login object
    """
    print("\n=== Login ===")
    users = load_users()

    uid = input("UserID: ").strip()
    if uid not in users:
        print("UserID does not exist. Exiting application.")
        sys.exit(0)

    pwd_input = input("Password: ").strip()
    pwd_stored, auth = users[uid]

    if pwd_input != pwd_stored:
        print("Password does not match. Exiting application.")
        sys.exit(0)

    lg = Login(UserID=uid, Password=pwd_input, Authorization=auth)
    print(f"Login successful. Authorization: {lg.Authorization}")
    return lg


# =========================
#   Authorization Behavior
# =========================
def admin_enter_employees() -> List[Employee]:
    """Admin can enter employee detail data; press Enter on ID to finish."""
    print("\n=== Admin: Enter Employee Details (press Enter on ID to finish) ===")
    employees: List[Employee] = []
    while True:
        emp_id = input("Employee ID: ").strip()
        if emp_id == "":
            break
        name = input("Name: ").strip()
        dept = input("Department: ").strip()

        # salary with validation
        while True:
            try:
                salary_str = input("Annual Salary: ").strip()
                salary = float(salary_str)
                if salary < 0:
                    raise ValueError
                break
            except ValueError:
                print("  Enter a valid non-negative number for salary.")

        employees.append(Employee(emp_id, name, dept, salary))
        print(f"  Added {name} (${salary:,.2f})")

    return employees


def show_report(current_user: Login, employees: List[Employee]) -> None:
    """
    Display must begin with the signed-in user's credentials (UserID/Password/Authorization),
    then show detail and totals for employees.
    """
    print("\n=== Report (Signed-in User First) ===")
    print(
        f"UserID: {current_user.UserID} | "
        f"Password: {current_user.Password} | "
        f"Authorization: {current_user.Authorization}"
    )

    print("\n--- Employee Detail ---")
    if not employees:
        print("No employee data available.")
    else:
        for e in employees:
            print(f"ID: {e.emp_id} | Name: {e.name} | Dept: {e.department} | Salary: ${e.salary:,.2f}")

    total = sum(e.salary for e in employees)
    count = len(employees)
    avg = (total / count) if count else 0.0

    print("-" * 40)
    print(f"Total Employees: {count}")
    print(f"Total Salary:   ${total:,.2f}")
    print(f"Average Salary: ${avg:,.2f}")


# =========================
#   Orchestrator
# =========================
def main() -> None:
    # Part 1: Create/append users, then display from file
    part1_collect_users()

    # Part 2: Login and branch by Authorization
    logged_in = login_process()

    if logged_in.Authorization == "Admin":
        employees = admin_enter_employees()
        show_report(logged_in, employees)
    else:  # "User" — report only
        employees: List[Employee] = []  # no entry allowed
        show_report(logged_in, employees)

    print("\n=== Program Complete ===")


if __name__ == "__main__":
    main()
