import scipy.io as sio
import numpy as np
import svm
from functools import partial

# ===================== ЧАСТЬ 1 =====================
data = sio.loadmat('dataset1.mat')
X = data['X']
y = data['y'].astype(np.float64)

svm.visualize_boundary_linear(X, y, None, 'Исходные данные')

model1 = svm.svm_train(X, y, 1, svm.linear_kernel, 0.001, 20)
svm.visualize_boundary_linear(X, y, model1, 'Разделяющая граница при C=1')

model100 = svm.svm_train(X, y, 100, svm.linear_kernel, 0.001, 20)
svm.visualize_boundary_linear(X, y, model100, 'Разделяющая граница при C=100')

# ===================== ЧАСТЬ 2 =====================
svm.contour(1)
svm.contour(3)

data2 = sio.loadmat('dataset2.mat')

X2 = data2['X']
y2 = data2['y'].astype(np.float64)
svm.visualize_boundary_linear(X2, y2, None, 'Данные из dataset2.mat')

C = 1.0
sigma = 0.1
gaussian = svm.partial(svm.gaussian_kernel, sigma=sigma)
gaussian.__name__ = svm.gaussian_kernel.__name__
model_g = svm.svm_train(X2, y2, C, gaussian)
svm.visualize_boundary(X2, y2, model_g, 'Гауссово ядро, sigma=0.1')

# ===================== ЧАСТЬ 3 =====================
data3 = sio.loadmat('dataset3.mat')
X3   = data3['X']
y3   = data3['y'].astype(np.float64)
Xval = data3['Xval']
yval = data3['yval'].astype(np.float64)

svm.visualize_boundary_linear(X3, y3, None, 'Обучающая выборка')
svm.visualize_boundary_linear(Xval, yval, None, 'Тестовая выборка')

C = 1.0
sigma = 0.5
g_bad = partial(svm.gaussian_kernel, sigma=sigma)
g_bad.__name__ = svm.gaussian_kernel.__name__
model_bad = svm.svm_train(X3, y3, C, g_bad)
svm.visualize_boundary(X3, y3, model_bad, 'C=1, sigma=0.5')

best_error = float('inf')
best_C = best_sigma = None
best_model = None

for C in [0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30]:
    for sigma in [0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30]:
        g = partial(svm.gaussian_kernel, sigma=sigma)
        g.__name__ = svm.gaussian_kernel.__name__
        m = svm.svm_train(X3, y3, C, g)
        ypred = svm.svm_predict(m, Xval)
        error = np.mean(ypred != yval.ravel())
        if error < best_error:
            best_error = error
            best_C = C
            best_sigma = sigma
            best_model = m

print('Лучшая ошибка:', best_error)
print('Лучший C     :', best_C)
print('Лучшая sigma :', best_sigma)

svm.visualize_boundary(X3, y3, best_model, 'Лучшая модель — обучение')
svm.visualize_boundary(Xval, yval, best_model, 'Лучшая модель — тест')
