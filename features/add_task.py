
def add_task(task_title, tasks):

    # Remove extra spaces
    task_title = task_title.strip()

    # Check if task is empty
    if task_title == "":
        return None, "Please enter a task!"

    # Create task dictionary
    task = {
        "id": len(tasks) + 1,
        "title": task_title,
        "completed": False,
        "priority": "Medium"
    }

    # Add task to list
    tasks.append(task)

    return task, "Task added successfully!"
