import random

import pygame

from renderer import Rectangle

WHITE = (255, 255, 255)
GRAY = (120, 120, 120)


class RectDrawer:
    def __init__(self):
        self.start = None
        self.end = None
        self.color = WHITE
        self.fixed_color = None

    def get_rect(self):
        x1, y1 = self.start
        x2, y2 = self.end
        return pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.start = event.pos
            self.end = event.pos
            if self.fixed_color:
                self.color = self.fixed_color
            else:
                self.color = (random.randint(60, 255), random.randint(60, 255), random.randint(60, 255))

        elif event.type == pygame.MOUSEMOTION and self.start:
            self.end = event.pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.start:
            self.end = event.pos
            r = self.get_rect()
            self.start = None
            if r.width >= 4 and r.height >= 4:
                return Rectangle(r.centerx, r.centery, r.width, r.height, self.color)

        return None

    def draw(self, surface):
        if self.start:
            pygame.draw.rect(surface, self.color, self.get_rect())


class TextOptions:
    def __init__(self, x, y, options):
        self.options = options
        self.selected = 0
        self.font = pygame.font.Font(None, 24)
        self.rects = []
        for option in options:
            w, h = self.font.size(option)
            self.rects.append(pygame.Rect(x, y, w, h))
            x += w + 16

    @property
    def value(self):
        return self.options[self.selected]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in range(len(self.rects)):
                if self.rects[i].collidepoint(event.pos):
                    self.selected = i
                    return True
        return False

    def draw(self, surface):
        for i in range(len(self.options)):
            color = WHITE if i == self.selected else GRAY
            text = self.font.render(self.options[i], True, color)
            surface.blit(text, self.rects[i].topleft)


class Slider:
    def __init__(self, x, y, width, min_value, max_value, step, value, label=""):
        self.x = x
        self.y = y
        self.width = width
        self.min_value = min_value
        self.max_value = max_value
        self.step = step
        self.value = value
        self.label = label
        self.dragging = False
        self.font = pygame.font.Font(None, 22)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.x - 8 <= mx <= self.x + self.width + 8 and abs(my - self.y) <= 10:
                self.dragging = True
                return self.set_from_mouse(mx)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

        elif event.type == pygame.MOUSEMOTION and self.dragging:
            return self.set_from_mouse(event.pos[0])

        return False

    def set_from_mouse(self, mx):
        ratio = (mx - self.x) / self.width
        ratio = max(0, min(1, ratio))
        raw = self.min_value + ratio * (self.max_value - self.min_value)
        new_value = self.min_value + round((raw - self.min_value) / self.step) * self.step

        changed = new_value != self.value
        self.value = new_value
        return changed

    def draw(self, surface):
        pygame.draw.line(surface, GRAY, (self.x, self.y), (self.x + self.width, self.y), 2)

        ratio = (self.value - self.min_value) / (self.max_value - self.min_value)
        knob_x = self.x + ratio * self.width
        pygame.draw.rect(surface, WHITE, (knob_x - 4, self.y - 8, 8, 16))

        text = self.font.render(self.label + str(self.value), True, WHITE)
        surface.blit(text, (self.x, self.y - 26))
