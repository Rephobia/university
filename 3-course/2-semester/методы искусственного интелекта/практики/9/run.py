from PIL import Image
import numpy as np
from sklearn import linear_model
import matplotlib.pyplot as plt

im = Image.open('image.jpg')
data = np.array(im.getdata()).reshape([im.height, im.width, 3])

x = np.arange(0, im.width)
X = np.array([x, x**2.0, x**3.0, x**4.0, x**5.0]).transpose()

bits_per_channel = 5
threshold = 2 ** (bits_per_channel - 1) - 1

pix = im.load()

for r in range(im.height):
    for ch in range(3):
        y = data[r, :, ch]
        lm = linear_model.LinearRegression()
        lm.fit(X, y)
        predicted = lm.predict(X)

        diff = y - predicted
        diff = np.clip(diff, -threshold, threshold)

        y_new = predicted + diff
        y_new = np.clip(np.round(y_new), 0, 255).astype(np.uint8)

        # записываем обратно в изображение
        for c in range(im.width):
            l = list(pix[c, r])
            l[ch] = int(y_new[c])
            pix[c, r] = tuple(l)

im.show()

# графики
row = 0
channels = {0: 'Red', 1: 'Green', 2: 'Blue'}
colors   = {0: 'red', 1: 'green', 2: 'blue'}

fig, axes = plt.subplots(3, 1, figsize=(12, 9), sharex=True)
fig.suptitle(f'Полиномиальная регрессия 5-й степени — строка {row}', fontsize=14)

for ch in [0, 1, 2]:
    y = data[row, :, ch]
    lm = linear_model.LinearRegression()
    lm.fit(X, y)
    predicted = lm.predict(X)

    ax = axes[ch]
    ax.plot(x, y, color=colors[ch], alpha=0.5,
            label=f'Реальные значения ({channels[ch]})')
    ax.plot(x, predicted, color='black', linewidth=2,
            label='Кривая регрессии')
    ax.set_ylabel(f'Оттенок {channels[ch]}')
    ax.set_ylim(0, 255)
    ax.grid(True, linestyle='--', alpha=0.5)
    ax.legend(loc='upper right', fontsize=9)
    ax.set_title(f'Канал {channels[ch]}', fontsize=11)

axes[-1].set_xlabel('Номер пикселя в строке')
plt.tight_layout()
plt.show()
