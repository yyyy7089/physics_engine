import time

import pygame

from physics import *
from renderer import *
from timing import *
from ui import *

WIDTH, HEIGHT = 960, 640
TICKS_PER_FRAME = 4
STATIC_COLOR = (120, 120, 120)
DESPAWN_DISTANCE = 2000


def is_far_off_screen(body):
    left = body.x - body.width / 2
    right = body.x + body.width / 2
    top = body.y - body.height / 2
    bottom = body.y + body.height / 2
    return (right < -DESPAWN_DISTANCE or left > WIDTH + DESPAWN_DISTANCE
            or bottom < -DESPAWN_DISTANCE or top > HEIGHT + DESPAWN_DISTANCE)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("project")
    stats_font = pygame.font.Font(None, 22)

    renderer = Renderer(screen)
    world = World(gravity=980.0)

    lag_clock = LagClock(TICKS_PER_FRAME)
    frame_limiter = FrameLimiter()
    tps_counter = RateCounter()
    fps_counter = RateCounter()

    tps_slider = Slider(20, 40, 240, 0, FPS * 9, FPS, FPS * TICKS_PER_FRAME, label="TPS ")
    gravity_slider = Slider(20, 90, 240, -1960, 1960, 98, int(world.gravity), label="Gravity ")
    body_type = TextOptions(20, 115, ["Dynamic", "Static"])
    rect_drawer = RectDrawer()
    resume_tps = tps_slider.value

    def set_tps(tps):
        nonlocal resume_tps
        tps_slider.value = tps
        lag_clock.set_steps_per_frame(tps // FPS)
        if tps > 0:
            resume_tps = tps

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                set_tps(resume_tps if lag_clock.paused else 0)
            if tps_slider.handle_event(event):
                set_tps(tps_slider.value)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                target = renderer.pick(event.pos)
                if target is not None:
                    world.remove(target)
                    renderer.remove(target)
            if gravity_slider.handle_event(event):
                world.gravity = gravity_slider.value
            if body_type.handle_event(event):
                continue
            if not tps_slider.dragging and not gravity_slider.dragging:
                rect_drawer.fixed_color = STATIC_COLOR if body_type.value == "Static" else None
                new_rect = rect_drawer.handle_event(event)
                if new_rect is not None:
                    if body_type.value == "Static":
                        world.add_static(new_rect)
                    else:
                        world.add_dynamic(new_rect)
                    renderer.add(new_rect)

        steps = lag_clock.tick()
        for _ in range(steps):
            world.step(lag_clock.fixed_dt)
        tps_counter.add(steps)

        for body in [b for b in world.dynamic_bodies if is_far_off_screen(b)]:
            world.remove(body)
            renderer.remove(body)

        if frame_limiter.ready():
            renderer.render(lag_clock.alpha)
            rect_drawer.draw(screen)
            tps_slider.draw(screen)
            gravity_slider.draw(screen)
            body_type.draw(screen)
            stats = stats_font.render(
                f"TPS {tps_counter.rate:.0f} | FPS {fps_counter.rate:.0f}", True, WHITE)
            screen.blit(stats, (WIDTH - stats.get_width() - 20, 20))
            pygame.display.flip()
            fps_counter.add()

        wait = min(lag_clock.time_until_next_step(), frame_limiter.time_until_ready())
        time.sleep(wait)

    pygame.quit()


if __name__ == "__main__":
    main()
