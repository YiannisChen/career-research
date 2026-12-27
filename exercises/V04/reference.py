"""Fixed version of the thumbnail task queue."""
from collections import deque


class TaskQueue:
    """FIFO task queue with a retry limit.

    Expected behaviour:
    - each TaskQueue instance holds its own tasks;
    - add() returns False for an id this queue has already seen;
    - claim() hands out the oldest pending task and records the attempt;
    - a task is claimed at most max_attempts times, then it is "dead";
    - history(task_id) lists what happened to that task only.
    """

    def __init__(self, max_attempts=3):
        self.max_attempts = max_attempts
        self._tasks = {}
        self._pending = deque()

    def add(self, task_id, history=None):
        """history: events that happened before the task reached this queue."""
        if task_id in self._tasks:
            return False
        history = list(history or [])
        history.append("added")
        self._tasks[task_id] = {"state": "pending", "attempts": 0, "history": history}
        self._pending.append(task_id)
        return True

    def claim(self):
        if not self._pending:
            return None
        task_id = self._pending.popleft()
        task = self._tasks[task_id]
        task["state"] = "running"
        task["attempts"] += 1
        task["history"].append("claimed")
        return task_id

    def complete(self, task_id):
        task = self._running(task_id)
        task["state"] = "done"
        task["history"].append("done")

    def fail(self, task_id):
        task = self._running(task_id)
        task["history"].append("failed")
        if task["attempts"] >= self.max_attempts:
            task["state"] = "dead"
        else:
            task["state"] = "pending"
            self._pending.append(task_id)
        return task["state"]

    def status(self, task_id):
        return self._tasks[task_id]["state"]

    def history(self, task_id):
        return list(self._tasks[task_id]["history"])

    def _running(self, task_id):
        task = self._tasks[task_id]
        if task["state"] != "running":
            raise ValueError(f"{task_id} is {task['state']}")
        return task
