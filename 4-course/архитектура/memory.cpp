#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string>
#include <cstring>
#include <vector>
#include <complex>
#include <cmath>
#include <fcntl.h>
#include <unistd.h>

double get_time()
{
	struct timespec ts;
	clock_gettime(CLOCK_MONOTONIC, &ts);
	return ts.tv_sec + ts.tv_nsec / 1e9;
}

class Test {
public:
	virtual double run(size_t size) = 0;
	virtual std::string name() = 0;
	virtual ~Test() = default;
};

class MatrixInt : public Test {
public:
	std::string name() override {
		return "Умножение целочисленных матриц";
	}

	double run(size_t n) override {
		std::vector<int> a(n * n, 2);
		std::vector<int> b(n * n, 3);
		std::vector<int> c(n * n, 0);

		double start = get_time();

		for (size_t i = 0; i < n; i++)
			for (size_t k = 0; k < n; k++)
				for (size_t j = 0; j < n; j++)
					c[i * n + j] += a[i * n + k] * b[k * n + j];

		double end = get_time();

		volatile int result = c[0];

		return (end - start) * 1000;
	}
};

class MatrixFloat : public Test {
public:
	std::string name() override {
		return "Умножение матриц с плавающей точкой";
	}

	double run(size_t n) override {
		std::vector<double> a(n * n, 2.5);
		std::vector<double> b(n * n, 3.5);
		std::vector<double> c(n * n, 0);

		double start = get_time();

		for (size_t i = 0; i < n; i++)
			for (size_t k = 0; k < n; k++)
				for (size_t j = 0; j < n; j++)
					c[i * n + j] += a[i * n + k] * b[k * n + j];

		double end = get_time();

		volatile double result = c[0];

		return (end - start) * 1000;
	}
};

class Allocation : public Test {
public:
	std::string name()
	{
		return "Выделение памяти";
	}

	double run(size_t size) override
	{
		double start = get_time();

		void* ptr = malloc(size);

		double end = get_time();

		if (!ptr) {
			printf("Ошибка выделения памяти!\n");
			exit(1);
		}

		free(ptr);

		return (end - start) * 1000;
	}	
};

class Copy : public Test {
public:
	std::string name()
	{
		return "Копирование памяти";
	}

	double run(size_t size) override
	{
		void* src = malloc(size);
		void* dst = malloc(size);

		if (!src || !dst) {
			printf("Ошибка выделения памяти!\n");
			free(src);
			free(dst);
			exit(1);
		}

		memset(src, 0xAA, size);
		memset(dst, 0, size);

		double start = get_time();

		memcpy(dst, src, size);

		double end = get_time();

		free(src);
		free(dst);

		return (end - start) * 1000;
	}
};


class FFT : public Test {
public:
	std::string name() override {
		return "Быстрое преобразование Фурье (FFT)";
	}

	double run(size_t size) override {
		std::vector<std::complex<double>> data(size);

		for (size_t i = 0; i < size; i++)
			data[i] = std::complex<double>(sin(i), cos(i));

		double start = get_time();

		for (size_t i = 1, j = 0; i < size; i++) {
			size_t bit = size >> 1;

			for (; j & bit; bit >>= 1)
				j ^= bit;

			j ^= bit;

			if (i < j)
				std::swap(data[i], data[j]);
		}

		const double PI = acos(-1.0);

		for (size_t len = 2; len <= size; len <<= 1) {
			double angle = -2.0 * PI / len;
			std::complex<double> wlen(cos(angle), sin(angle));

			for (size_t i = 0; i < size; i += len) {
				std::complex<double> w(1);

				for (size_t j = 0; j < len / 2; j++) {
					auto u = data[i + j];
					auto v = data[i + j + len / 2] * w;

					data[i + j] = u + v;
					data[i + j + len / 2] = u - v;

					w *= wlen;
				}
			}
		}

		double end = get_time();

		volatile double result = data[0].real();

		return (end - start) * 1000;
	}
};

class DiskWrite : public Test {
public:
	std::string name() override {
		return "Запись данных на диск";
	}

	double run(size_t size) override {
		size *= 1024 * 1024;

		std::vector<char> data(size, 'A');

		char path[] = "/tmp/benchmarkXXXXXX";
		int fd = mkstemp(path);

		if (fd < 0) {
			perror("Ошибка создания файла");
			exit(1);
		}

		double start = get_time();

		size_t written = 0;

		while (written < size) {
			ssize_t result = write(fd, data.data() + written, size - written);

			if (result <= 0) {
				perror("Ошибка записи");
				close(fd);
				unlink(path);
				exit(1);
			}

			written += result;
		}

		fsync(fd);

		double end = get_time();

		close(fd);
		unlink(path);

		return (end - start) * 1000;
	}
};

class DiskRead : public Test {
public:
	std::string name() override {
		return "Чтение данных с диска";
	}

	double run(size_t size) override {
		size *= 1024 * 1024;

		std::vector<char> data(size, 'A');
		std::vector<char> buffer(size);

		char path[] = "/tmp/benchmarkXXXXXX";
		int fd = mkstemp(path);

		if (fd < 0) {
			perror("Ошибка создания файла");
			exit(1);
		}

		// Подготавливаем файл до начала измерения
		size_t written = 0;

		while (written < size) {
			ssize_t result = write(fd, data.data() + written, size - written);

			if (result <= 0) {
				perror("Ошибка записи");
				close(fd);
				unlink(path);
				exit(1);
			}

			written += result;
		}

		fsync(fd);
		lseek(fd, 0, SEEK_SET);

		double start = get_time();

		size_t total = 0;

		while (total < size) {
			ssize_t result = read(fd, buffer.data() + total, size - total);

			if (result <= 0) {
				perror("Ошибка чтения");
				close(fd);
				unlink(path);
				exit(1);
			}

			total += result;
		}

		double end = get_time();

		close(fd);
		unlink(path);

		return (end - start) * 1000;
	}
};

void run_test(size_t size, int runs, Test& test, const char* unit)
{
	double sum = 0;
	double min = 1e9;
	double max = 0;

	printf("\n=======================================\n");
	printf("       %s\n", test.name().c_str());
	printf("=======================================\n");

	printf("\nРазмер: %zu %s\n", size, unit);

	for (int i = 0; i < runs; i++) {
		double result = test.run(size);

		printf("Прогон %2d: %.4f мс\n", i + 1, result);

		sum += result;

		if (result < min) min = result;
		if (result > max) max = result;
	}

	printf("-----------------------------\n");
	printf("Среднее: %.4f мс\n", sum / runs);
	printf("Минимум: %.4f мс\n", min);
	printf("Максимум: %.4f мс\n", max);
}

int main()
{
	int runs;

	printf("Введите количество прогонов: ");

	if (scanf("%d", &runs) != 1 || runs <= 0 || runs > 10000) {
		printf("Некорректное количество прогонов!\n");
		return 1;
	}

	size_t matrix_size;
	size_t fft_size;
	size_t disk_size;
	size_t memory_size;

	printf("Размер блока памяти (МБ): ");
	scanf("%zu", &memory_size);

	printf("Размер матрицы (N x N): ");
	scanf("%zu", &matrix_size);

	printf("Размер FFT (степень двойки): ");
	scanf("%zu", &fft_size);

	printf("Размер файла (МБ): ");
	scanf("%zu", &disk_size);

	Allocation allocation_test;
	Copy copy_test;

	MatrixInt matrix_int_test;
	MatrixFloat matrix_float_test;

	FFT fft_test;

	DiskWrite disk_write_test;
	DiskRead disk_read_test;

	run_test(memory_size * 1024 * 1024, runs, allocation_test, "байт");
	run_test(memory_size * 1024 * 1024, runs, copy_test, "байт");

	run_test(matrix_size, runs, matrix_int_test, "x элементов");
	run_test(matrix_size, runs, matrix_float_test, "x элементов");

	run_test(fft_size, runs, fft_test, "элементов");

	run_test(disk_size, runs, disk_write_test, "МБ");
	run_test(disk_size, runs, disk_read_test, "МБ");

	return 0;
}
