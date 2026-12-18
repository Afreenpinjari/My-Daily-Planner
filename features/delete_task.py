
def delete_task(task_id, tasks):

    for task in tasks:

        if task["id"] == task_id:

            tasks.remove(task)

            return True, "Task deleted successfully!"

    return False, "Task not found!"
