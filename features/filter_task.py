
def filter_task(filter_type, tasks):

    if filter_type == "All":
        return tasks.copy()

    elif filter_type == "Completed":

        return [
            task for task in tasks
            if task["completed"] == True
        ]

    elif filter_type == "Pending":

        return [
            task for task in tasks
            if task["completed"] == False
        ]

    else:
        return []
