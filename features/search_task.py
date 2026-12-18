
def search_task(keyword, tasks):

    keyword = keyword.strip().lower()

    if keyword == "":
        return []

    results = []

    for task in tasks:

        if keyword in task["title"].lower():
            results.append(task)

    return results
