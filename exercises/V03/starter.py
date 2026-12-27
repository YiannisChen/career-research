"""V03: TaskQueue. Standard library only."""


class InvalidTransition(Exception):
    """The task exists but is not in a state that allows this operation."""


class TaskQueue:
    """FIFO task queue with deduplication, acknowledgement and a retry limit.

    Task states: "pending", "running", "done", "dead".
    """

    def __init__(self, max_attempts=3):
        """max_attempts is how many times one task may be claimed. Raise ValueError if < 1."""
        raise NotImplementedError

    def add(self, task_id):
        """Queue a new task. Return False (and do nothing) if the id was ever added before."""
        raise NotImplementedError

    def claim(self):
        """Hand out the oldest pending task id and mark it running. Return None if there is none."""
        raise NotImplementedError

    def complete(self, task_id):
        """running -> done. KeyError for unknown ids, InvalidTransition otherwise."""
        raise NotImplementedError

    def fail(self, task_id):
        """running -> pending (back of the queue), or dead once attempts are used up.

        Return the new state. Same errors as complete().
        """
        raise NotImplementedError

    def status(self, task_id):
        """Current state of the task. KeyError for unknown ids."""
        raise NotImplementedError
