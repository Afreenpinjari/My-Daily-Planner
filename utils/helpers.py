
from datetime import datetime, date
import re


# Validate task title
def validate_task_title(title):

    title = title.strip()

    if not title:
        return False, "Task title cannot be empty!"

    if len(title) > 100:
        return False, "Task title cannot exceed 100 characters!"

    return True, "Valid task title!"


# Format date
def format_date(date_value):

    if not date_value:
        return "No due date"

    try:
        parsed_date = datetime.strptime(
            date_value, "%Y-%m-%d"
        )

        return parsed_date.strftime("%d %b %Y")

    except ValueError:
        return "Invalid date"


# Check overdue task
def is_overdue(due_date, completed):

    if not due_date or completed:
        return False

    try:
        task_date = datetime.strptime(
            due_date, "%Y-%m-%d"
        ).date()

        return task_date < date.today()

    except ValueError:
        return False


# Calculate completion percentage
def calculate_progress(total, completed):

    if total == 0:
        return 0

    return round((completed / total) * 100)


# Validate task title using regex
def contains_valid_characters(title):

    pattern = r"^[a-zA-Z0-9\s.,!?'-]+$"

    return bool(re.match(pattern, title))
