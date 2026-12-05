#include <avr/io.h>
#define F_CPU 16000000UL
#include <util/delay.h>

void setup() {
	// Светодиоды D0-D7 как выходы
	DDRD = 0b11111111;
	PORTD = 0b00000000; //начальное состояние выключено
	
	// Пин PC0 (A0) как вход
	DDRC &= ~(1 << PC0);
	// Отключаем внутреннюю подтяжку
	PORTC &= ~(1 << PC0);
}

int main() {
	while (1) {
			if (PINC & (1 << PC0)) {
				// Кнопка НАЖАТА ? +5V ? горят НЕЧЁТНЫЕ
				PORTD = 0b10101010;  // D1, D3, D5, D7
				} else {
				// Кнопка ОТПУЩЕНА ? 0V через резистор ? горят ЧЁТНЫЕ
				PORTD = 0b01010101;  // D0, D2, D4, D6
			}
	}

	return 0;
}