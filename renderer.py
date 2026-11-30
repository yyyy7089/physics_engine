import pygame


class Rectangle:
    def __init__(self, x, y, width, height, color=(255, 255, 255),
                 layer=0, outline=0):
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.height = float(height)
        self.color = color
        self.vx = 0.0
        self.vy = 0.0
        self.layer = layer
        self.outline = outline
        self.visible = True
        self.snapshot()

    def contains(self, px, py):
        return (abs(px - self.x) <= self.width / 2
                and abs(py - self.y) <= self.height / 2)

    def snapshot(self):
        self.prev_x = self.x
        self.prev_y = self.y

    def draw(self, surface, alpha=1.0):
        x = self.prev_x + (self.x - self.prev_x) * alpha
        y = self.prev_y + (self.y - self.prev_y) * alpha
        rect = pygame.Rect(0, 0, round(self.width), round(self.height))
        rect.center = (round(x), round(y))
        pygame.draw.rect(surface, self.color, rect, self.outline)


class Renderer:
    def __init__(self, surface, background=(20, 20, 30)):
        self.surface = surface
        self.background = background
        self._queue = []
        self._dirty = False

    def add(self, obj):
        if obj not in self._queue:
            self._queue.append(obj)
            self._dirty = True
        return obj

    def remove(self, obj):
        if obj in self._queue:
            self._queue.remove(obj)

    def clear(self):
        self._queue.clear()

    def __len__(self):
        return len(self._queue)

    def __iter__(self):
        return iter(self._queue)

    def render(self, alpha=1.0):
        if self._dirty:
            self._queue.sort(key=lambda o: o.layer)
            self._dirty = False

        self.surface.fill(self.background)
        for obj in self._queue:
            if obj.visible:
                obj.draw(self.surface, alpha)

    def pick(self, pos):
        for obj in reversed(self._queue):
            if obj.visible and obj.contains(*pos):
                return obj
        return None

    def mark_dirty(self):
        self._dirty = True
