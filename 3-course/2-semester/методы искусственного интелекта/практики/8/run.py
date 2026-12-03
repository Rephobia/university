from PIL import Image

im = Image.open('cat.jpg')
w, h = im.size

border_size = 50
frame_color = (139, 69, 19)

new_w = w + 2 * border_size
new_h = h + 2 * border_size

framed = Image.new(im.mode, (new_w, new_h), frame_color)

framed.paste(im, (border_size, border_size))

framed.save('framed.png', 'PNG')
framed.show()
