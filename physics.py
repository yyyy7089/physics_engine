def overlap(a, b):
    dx = b.x - a.x
    dy = b.y - a.y
    ox = (a.width + b.width) / 2 - abs(dx)
    oy = (a.height + b.height) / 2 - abs(dy)
    if ox <= 0 or oy <= 0:
        return None
    if ox < oy:
        return ox, (1.0 if dx > 0 else -1.0), 0.0
    return oy, 0.0, (1.0 if dy > 0 else -1.0)


class World:
    def __init__(self, gravity=980.0, iterations=4):
        self.gravity = gravity
        self.iterations = iterations
        self.dynamic_bodies = []
        self.static_bodies = []

    def add_dynamic(self, body):
        if body not in self.dynamic_bodies:
            self.dynamic_bodies.append(body)
        return body

    def add_static(self, body):
        if body not in self.static_bodies:
            self.static_bodies.append(body)
        return body

    def remove(self, body):
        if body in self.dynamic_bodies:
            self.dynamic_bodies.remove(body)
        if body in self.static_bodies:
            self.static_bodies.remove(body)

    def step(self, dt):
        for body in self.static_bodies:
            body.snapshot()
        for body in self.dynamic_bodies:
            body.snapshot()
            body.vy += self.gravity * dt
            body.x += body.vx * dt
            body.y += body.vy * dt

        for _ in range(self.iterations):
            self._resolve_dynamic_pairs()
            self._resolve_static_pairs()

    def _resolve_static_pairs(self):
        for body in self.dynamic_bodies:
            for wall in self.static_bodies:
                hit = overlap(wall, body)
                if hit is None:
                    continue
                depth, nx, ny = hit
                body.x += nx * depth
                body.y += ny * depth
                if body.vx * nx < 0:
                    body.vx = 0.0
                if body.vy * ny < 0:
                    body.vy = 0.0

    def _resolve_dynamic_pairs(self):
        bodies = self.dynamic_bodies
        for i in range(len(bodies)):
            a = bodies[i]
            for j in range(i + 1, len(bodies)):
                b = bodies[j]
                hit = overlap(a, b)
                if hit is None:
                    continue
                depth, nx, ny = hit
                half = depth / 2
                a.x -= nx * half
                a.y -= ny * half
                b.x += nx * half
                b.y += ny * half
                closing = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny
                if closing < 0:
                    a.vx += nx * closing / 2
                    a.vy += ny * closing / 2
                    b.vx -= nx * closing / 2
                    b.vy -= ny * closing / 2
