
def edit_task(task_id, new_title, tasks):

    new_title = new_title.strip()

    if new_title == "":
        return False, "Task title cannot be empty!"

    for task in tasks:

        if task["id"] == task_id:

            task["title"] = new_title

            return True, "Task updated successfully!"

    return False, "Task not found!"
