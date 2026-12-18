
def complete_task(task_id, tasks):

    # Search for the task
    for task in tasks:

        if task["id"] == task_id:

            # Change completion status
            if task["completed"] == False:
                task["completed"] = True
                return "Task completed successfully!"

            else:
                task["completed"] = False
                return "Task marked as pending!"

    return "Task not found!"
