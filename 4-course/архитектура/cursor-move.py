from pynput import keyboard
from pynput.mouse import Controller

mouse = Controller()

speed = 10

def on_press(key):
    x, y = mouse.position

    if key == keyboard.Key.up:
        y -= speed

    elif key == keyboard.Key.down:
        y += speed

    elif key == keyboard.Key.left:
        x -= speed

    elif key == keyboard.Key.right:
        x += speed

    elif key == keyboard.Key.esc:
        return False

    mouse.position = (x, y)


print("Управление мышью стрелками включено.")
print("ESC  для выхода.")

try:
    with keyboard.Listener(on_press=on_press, suppress=True) as listener:
        listener.join()

except KeyboardInterrupt:
    pass

finally:
    print("Управление отключено.")
