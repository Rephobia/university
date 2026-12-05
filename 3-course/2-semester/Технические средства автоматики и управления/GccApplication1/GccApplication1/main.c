/*
 * GccApplication1.c
 *
 * Created: 01.07.2026 10:10:34
 * Author : erdyakov
 */ 

#include <avr/io.h>
#define LED_D_MASK 0b11111100
#define  LED_B_BMASK 0b00000011

void PortSet (void)
{
	DDRD |= LED_D_MASK;
	DDRB |= LED_B_BMASK;
	
}

void On (void)
{
	PORTD |=LED_D_MASK;
	PORTB|=LED_B_BMASK;
}

void Off (void)
{
	PORTD &=~LED_D_MASK;
	PORTB &=~LED_B_BMASK;
}

void Button (void)
{
	DDRC &=~(1<<PC0);
	PORTC &=~(1<<PC0);
}

unsigned char Read (void)
{
	if ((PINC &(1<<PC0))!=0)
	{
		return 1;
	}
	else
	{
		return 0;
	}
}

void Timer1 (void)
{
	
	TCCR1A=0;
	TCCR1B=0;
	OCR1A=7812;
	TCCR1B =(1<<WGM12)|(1<<CS12)|(1<<CS10)
}

void TimerWt (void)
{
	while
}

int main(void)
{
    /* Replace with your application code */
    while (1) 
    {
    }
}

