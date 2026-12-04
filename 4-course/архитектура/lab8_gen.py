import numpy as np

# Параметры
fs = 1000.0          # частота дискретизации (условная)
duration = 64000     # количество точек (как в буфере из методички)
t = np.arange(duration) / fs

# Частотно-модулированный сигнал (несущая ~100 Гц, девиация ~20 Гц)
carrier_freq = 100.0
mod_freq = 2.0
deviation = 20.0
instant_phase = 2 * np.pi * carrier_freq * t + (deviation / mod_freq) * np.sin(2 * np.pi * mod_freq * t)
signal = np.sin(instant_phase)

# Оцифровка 8-разрядным АЦП (0..255)
adc_data = ((signal + 1.0) / 2.0 * 255).astype(np.uint8)

adc_data.tofile("signal.dat")
print(f"Файл signal.dat создан, размер: {len(adc_data)} байт")
