from dataclasses import dataclass


class StaleLease(Exception):
    pass


@dataclass(frozen=True)
class Lease:
    job_id: str
    token: int
    attempt: int


class JobStore:
    def __init__(self, clock, lease_seconds=30, max_attempts=3):
        self.clock, self.ttl, self.max_attempts = clock, lease_seconds, max_attempts
        self._jobs = {}  # insertion order = add order
        self._token = 0

    def add(self, job_id):
        if job_id in self._jobs:
            return False
        self._jobs[job_id] = {"state": "pending", "attempts": 0, "token": 0, "expires": 0, "result": None}
        return True

    def _give_back(self, job):
        job["state"] = "dead" if job["attempts"] >= self.max_attempts else "pending"

    def _get(self, job_id):
        job = self._jobs[job_id]
        if job["state"] == "running" and self.clock() >= job["expires"]:
            self._give_back(job)
        return job

    def claim(self, worker_id):
        ready = [(self._jobs[j]["attempts"], i, j) for i, j in enumerate(self._jobs)
                 if self._get(j)["state"] == "pending"]
        if not ready:
            return None
        job_id = min(ready)[2]
        job = self._jobs[job_id]
        self._token += 1
        job.update(state="running", attempts=job["attempts"] + 1, token=self._token,
                   expires=self.clock() + self.ttl)
        return Lease(job_id, self._token, job["attempts"])

    def _owned(self, job_id, token):
        job = self._get(job_id)
        if job["state"] != "running" or job["token"] != token:
            raise StaleLease(job_id)
        return job

    def heartbeat(self, job_id, token):
        self._owned(job_id, token)["expires"] = self.clock() + self.ttl

    def complete(self, job_id, token, result):
        self._owned(job_id, token).update(state="done", result=result)

    def fail(self, job_id, token):
        self._give_back(self._owned(job_id, token))

    def status(self, job_id):
        return self._get(job_id)["state"]

    def result(self, job_id):
        return self._jobs[job_id]["result"]
