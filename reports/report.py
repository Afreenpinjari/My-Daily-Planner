from datetime import date, timedelta
from database.db import get_all_tasks


# --------------------------------
# COMMON REPORT CALCULATION
# --------------------------------

def calculate_report(tasks):

    total = len(tasks)

    completed = sum(
        1 for task in tasks
        if task["completed"]
    )

    pending = total - completed

    if total == 0:
        productivity = 0
    else:
        productivity = round(
            (completed / total) * 100
        )

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "productivity": productivity
    }


# --------------------------------
# FILTER TASKS BY DATE RANGE
# --------------------------------

def get_tasks_by_date_range(start_date, end_date):

    all_tasks = get_all_tasks()

    filtered_tasks = []

    for task in all_tasks:

        created_at = task["created_at"]

        # Convert database timestamp into date
        task_date = date.fromisoformat(
            created_at[:10]
        )

        if start_date <= task_date <= end_date:
            filtered_tasks.append(task)

    return filtered_tasks


# --------------------------------
# DAILY REPORT
# --------------------------------

def get_daily_report(report_date=None):

    if report_date is None:
        report_date = date.today()

    tasks = get_tasks_by_date_range(
        report_date,
        report_date
    )

    report = calculate_report(tasks)

    report["period"] = "Daily"
    report["date"] = report_date.strftime("%d %B %Y")

    return report


# --------------------------------
# WEEKLY REPORT
# --------------------------------

def get_weekly_report():

    today = date.today()

    # Last 7 days including today
    start_date = today - timedelta(days=6)

    tasks = get_tasks_by_date_range(
        start_date,
        today
    )

    report = calculate_report(tasks)

    report["period"] = "Weekly"
    report["start_date"] = start_date.strftime("%d %B %Y")
    report["end_date"] = today.strftime("%d %B %Y")

    return report


# --------------------------------
# MONTHLY REPORT
# --------------------------------

def get_monthly_report():

    today = date.today()

    start_date = today.replace(day=1)

    tasks = get_tasks_by_date_range(
        start_date,
        today
    )

    report = calculate_report(tasks)

    report["period"] = "Monthly"
    report["month"] = today.strftime("%B %Y")

    return report


# --------------------------------
# ALL-TIME PRODUCTIVITY REPORT
# --------------------------------

def get_overall_report():

    tasks = get_all_tasks()

    report = calculate_report(tasks)

    report["period"] = "Overall"

    return report


# --------------------------------
# PRIORITY-WISE REPORT
# --------------------------------

def get_priority_report():

    tasks = get_all_tasks()

    priority_report = {
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for task in tasks:

        priority = task["priority"]

        if priority in priority_report:
            priority_report[priority] += 1

    return priority_report


# --------------------------------
# CATEGORY-WISE REPORT
# --------------------------------

def get_category_report():

    tasks = get_all_tasks()

    category_report = {}

    for task in tasks:

        category = task["category"]

        if category not in category_report:
            category_report[category] = 0

        category_report[category] += 1

    return category_report