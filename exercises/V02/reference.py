from collections import deque


class Counter:
    def __init__(self, start=0, step=1):
        if step <= 0:
            raise ValueError("step must be positive")
        self.start, self.step, self.value = start, step, start

    def increment(self):
        self.value += self.step
        return self.value

    def get(self):
        return self.value

    def reset(self):
        self.value = self.start


class RecentCounter:
    def __init__(self, window=3000):
        self.window = window
        self.times = deque()

    def ping(self, t):
        if self.times and t <= self.times[-1]:
            raise ValueError("t must increase")
        self.times.append(t)
        while self.times[0] < t - self.window:
            self.times.popleft()
        return len(self.times)

    def __len__(self):
        return len(self.times)
