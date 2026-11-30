import time

FPS = 60


class LagClock:
    def __init__(self, steps_per_frame=1, max_frame_time=0.25):
        self.set_steps_per_frame(steps_per_frame)
        self.max_frame_time = max_frame_time
        self.lag = 0.0
        self._last = time.perf_counter()

    def set_steps_per_frame(self, steps_per_frame):
        self.steps_per_frame = max(0, int(steps_per_frame))
        self.step_rate = FPS * self.steps_per_frame
        if self.step_rate > 0:
            self.fixed_dt = 1.0 / self.step_rate
        elif not hasattr(self, "fixed_dt"):
            self.fixed_dt = 1.0 / FPS

    @property
    def paused(self):
        return self.step_rate == 0

    def tick(self):
        now = time.perf_counter()
        elapsed = now - self._last
        self._last = now

        if self.paused:
            return 0

        if elapsed > self.max_frame_time:
            elapsed = self.max_frame_time

        self.lag += elapsed

        steps = 0
        while self.lag >= self.fixed_dt:
            self.lag -= self.fixed_dt
            steps += 1
        return steps

    @property
    def alpha(self):
        if self.paused:
            return min(self.lag / self.fixed_dt, 1.0)
        pending = self.lag + (time.perf_counter() - self._last)
        return min(pending / self.fixed_dt, 1.0)

    def time_until_next_step(self):
        if self.paused:
            return float("inf")
        pending = self.lag + (time.perf_counter() - self._last)
        return max(self.fixed_dt - pending, 0.0)

    def reset(self):
        self.lag = 0.0
        self._last = time.perf_counter()


class FrameLimiter:
    def __init__(self):
        self.interval = 1.0 / FPS
        self._next = time.perf_counter()

    def ready(self):
        now = time.perf_counter()
        if now < self._next:
            return False
        self._next += self.interval
        if self._next < now:
            self._next = now + self.interval
        return True

    def time_until_ready(self):
        return max(self._next - time.perf_counter(), 0.0)


class RateCounter:
    def __init__(self, window=1.0):
        self.window = window
        self.rate = 0.0
        self._count = 0
        self._start = time.perf_counter()

    def add(self, n=1):
        self._count += n
        now = time.perf_counter()
        if now - self._start >= self.window:
            self.rate = self._count / (now - self._start)
            self._count = 0
            self._start = now
