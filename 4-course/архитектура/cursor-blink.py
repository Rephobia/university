import time
import random
from Xlib import display

d = display.Display()
screen = d.screen()
root = screen.root

width = screen.width_in_pixels
height = screen.height_in_pixels

last_position = None
last_movement = time.time()
last_blink = time.time()

while True:
    pointer = root.query_pointer()
    x, y = pointer.root_x, pointer.root_y

    current_position = (x, y)
    now = time.time()

    if current_position != last_position:
        last_position = current_position
        last_movement = now
        last_blink = now

    elif now - last_movement >= 3:

        if now - last_blink >= 1:
            new_x = random.randint(0, width - 1)
            new_y = random.randint(0, height - 1)

            root.warp_pointer(new_x, new_y)
            d.sync()

            last_position = (new_x, new_y)
            last_blink = now

    time.sleep(0.05)
