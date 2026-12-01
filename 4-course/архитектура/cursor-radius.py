from Xlib import display
import math
import time

d = display.Display()
screen = d.screen()
root = screen.root

radius = int(input("Радиус окружности: "))
speed = float(input("Скорость (оборотов в минуту): "))

direction = input("Направление (1 — по часовой, -1 — против): ")
direction = int(direction)

# Центр окружности — текущее положение курсора
pointer = root.query_pointer()
center_x = pointer.root_x
center_y = pointer.root_y

# Угловая скорость
omega = 2 * math.pi * speed / 60

start_time = time.time()

print("Движение началось. Ctrl+C для остановки.")

try:
    while True:
        t = time.time() - start_time

        angle = direction * omega * t

        x = int(center_x + radius * math.cos(angle))
        y = int(center_y + radius * math.sin(angle))

        root.warp_pointer(x, y)
        d.sync()

        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nДвижение остановлено.")

finally:
    d.close()
