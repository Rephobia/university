#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string>
#include <cstring>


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

void run_test(size_t size, int runs, Test& test)
{
	double sum = 0;
	double min = 1e9;
	double max = 0;

	printf("\n=======================================\n");
	printf("       %s\n", test.name().c_str());
	printf("=======================================\n");

	printf("\nРазмер блока: %.2f МБ\n", size / (1024.0 * 1024.0));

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
	size_t size;
	int runs;

	printf("Введите размер блока памяти (МБ): ");

	if (scanf("%zu", &size) != 1 || size == 0 || size > 4096) {
		printf("Некорректный размер!\n");
		return 1;
	}

	printf("Введите количество прогонов: ");

	if (scanf("%d", &runs) != 1 || runs <= 0 || runs > 10000) {
		printf("Некорректное количество прогонов!\n");
		return 1;
	}

	size *= 1024 * 1024;

	Allocation allocation_test = Allocation{};
	run_test(size, runs, allocation_test);
	Copy copy_test = Copy{};
	run_test(size, runs, copy_test);

	return 0;
}
