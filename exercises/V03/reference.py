from collections import deque


class InvalidTransition(Exception):
    pass


class TaskQueue:
    def __init__(self, max_attempts=3):
        if max_attempts < 1:
            raise ValueError("max_attempts must be >= 1")
        self.max_attempts = max_attempts
        self._pending = deque()
        self._state = {}
        self._attempts = {}

    def add(self, task_id):
        if task_id in self._state:
            return False
        self._state[task_id] = "pending"
        self._attempts[task_id] = 0
        self._pending.append(task_id)
        return True

    def claim(self):
        if not self._pending:
            return None
        task_id = self._pending.popleft()
        self._state[task_id] = "running"
        self._attempts[task_id] += 1
        return task_id

    def _require_running(self, task_id):
        state = self._state[task_id]
        if state != "running":
            raise InvalidTransition(f"{task_id} is {state}")

    def complete(self, task_id):
        self._require_running(task_id)
        self._state[task_id] = "done"

    def fail(self, task_id):
        self._require_running(task_id)
        if self._attempts[task_id] >= self.max_attempts:
            self._state[task_id] = "dead"
        else:
            self._state[task_id] = "pending"
            self._pending.append(task_id)
        return self._state[task_id]

    def status(self, task_id):
        return self._state[task_id]
