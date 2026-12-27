"""V19: job store with leases, fencing tokens and redelivery. In memory, single thread."""
from dataclasses import dataclass


class StaleLease(Exception):
    """The caller's token is not the job's current, unexpired lease."""


@dataclass(frozen=True)
class Lease:
    job_id: str
    token: int     # strictly larger than every token issued before by this store
    attempt: int   # 1 for the first claim of this job


class JobStore:
    """Job states: "pending", "running", "done", "dead".

    A lease granted at time t is valid while clock() < t + lease_seconds.
    When a running job's lease has expired, the job is pending again (it may be
    claimed by anyone), or dead if it has already been claimed max_attempts times.
    status() must reflect this without anyone else calling the store first.
    """

    def __init__(self, clock, lease_seconds=30, max_attempts=3):
        raise NotImplementedError

    def add(self, job_id):
        """Add a pending job. False if the id already exists."""
        raise NotImplementedError

    def claim(self, worker_id):
        """Return a Lease for a pending job (jobs never claimed go out in the order added), or None."""
        raise NotImplementedError

    def heartbeat(self, job_id, token):
        """Extend the lease to clock() + lease_seconds. Raise StaleLease if not allowed."""
        raise NotImplementedError

    def complete(self, job_id, token, result):
        """running -> done, storing result. Raise StaleLease if not allowed."""
        raise NotImplementedError

    def fail(self, job_id, token):
        """Give the job back: pending, or dead if attempts are used up. Raise StaleLease if not allowed."""
        raise NotImplementedError

    def status(self, job_id):
        raise NotImplementedError

    def result(self, job_id):
        """Stored result, or None if the job is not done."""
        raise NotImplementedError
