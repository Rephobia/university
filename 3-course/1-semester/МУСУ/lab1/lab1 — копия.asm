.include "C:\VMLAB\include\m16def.inc"

;Таблица векторов прерываний:
jmp INITIAL
jmp A_PRESS
jmp B_PRESS
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp 0
jmp C_PRESS
jmp 0

.def freq_index = r18
.def run_flag   = r19

.equ F_MIN_IDX   = 0
.equ F_MAX_IDX   = 19
.equ F_START_IDX = 9       ; 9 = 1000 Гц

; =========================
; Таблица OCR1A для ЧАСТОТЫ МЕАНДРА
; f_меандра = F_CPU / (2 * (OCR1A + 1))
; =========================:
ocr_table:
.dw 4999  ; idx 0  -> 100 Hz
.dw 2499  ; idx 1  -> 200 Hz
.dw 1665  ; idx 2  -> 300 Hz
.dw 1249  ; idx 3  -> 400 Hz
.dw 999   ; idx 4  -> 500 Hz
.dw 832   ; idx 5  -> 600 Hz
.dw 713   ; idx 6  -> 700 Hz
.dw 624   ; idx 7  -> 800 Hz
.dw 554   ; idx 8  -> 900 Hz
.dw 499   ; idx 9  -> 1000 Hz
.dw 454   ; idx 10 -> 1100 Hz
.dw 416   ; idx 11 -> 1200 Hz
.dw 383   ; idx 12 -> 1300 Hz
.dw 356   ; idx 13 -> 1400 Hz
.dw 332   ; idx 14 -> 1500 Hz
.dw 311   ; idx 15 -> 1600 Hz
.dw 294   ; idx 16 -> 1700 Hz
.dw 277   ; idx 17 -> 1800 Hz
.dw 263   ; idx 18 -> 1900 Hz
.dw 249   ; idx 19 -> 2000 Hz

INITIAL:
    ldi r16, low(RAMEND)
    out SPL, r16
    ldi r16, high(RAMEND)
    out SPH, r16

    clr r16
    out TCCR1A, r16
    out TCCR1B, r16
    out TCNT1H, r16
    out TCNT1L, r16

    ; Настройка портов
    sbi DDRD, 5 ; PD5 = OC1A = выход
    cbi DDRD, 2 ; PD2 = вход (кнопка A)
    cbi DDRD, 3 ; PD3 = вход (кнопка B)
    sbi PORTD, 2 ; подтяжка PD2
    sbi PORTD, 3 ; подтяжка PD3
    cbi DDRB, 2 ; PB2 = вход (кнопка C)
    sbi PORTB, 2 ; подтяжка PB2


    ; Timer1: CTC, переключение OC1A, делитель 1
    ldi r16, (1<<COM1A0)
    out TCCR1A, r16

    ldi r16, (1<<WGM12) | (1<<CS10)
    out TCCR1B, r16

    ldi r16, (1<<ISC01) | (1<<ISC11)
    out MCUCR, r16

    ldi r16, (0<<ISC2)
    out MCUCSR, r16

    ; Сброс флагов
    ;ldi r16, (1<<INTF0) | (1<<INTF1) | (1<<INTF2)
    ;out GIFR, r16

    ; Разрешить INT0, INT1, INT2
    ldi r16, (1<<INT0) | (1<<INT1) | (1<<INT2)
    out GICR, r16

    ; Начальная частота = 1000 Гц (индекс 9)
    ldi freq_index, F_START_IDX
    ldi run_flag, 1

    rcall SET_OCR_FROM_TABLE
    sei

MAIN:
    rjmp MAIN

A_PRESS:
    cpi freq_index, F_MIN_IDX
    breq A_END
    dec freq_index
    rcall SET_OCR_FROM_TABLE
A_END:
    reti

B_PRESS:
    cpi freq_index, F_MAX_IDX
    breq B_END
    inc freq_index
    rcall SET_OCR_FROM_TABLE
B_END:
    reti

C_PRESS:
    tst run_flag
    breq START
STOP:
    clr run_flag
    ldi r16, 0
    out TCCR1A, r16
    out TCCR1B, r16
    reti

START:
    ldi r16, (1<<COM1A0)
    out TCCR1A, r16

    ldi r16, (1<<WGM12) | (1<<CS10)
    out TCCR1B, r16
    ldi run_flag, 1
    reti

SET_OCR_FROM_TABLE:
    ; Умножаем индекс на 2 для перевода в байтовый адрес
    mov r16, freq_index
    lsl r16

    ; Загружаем базовый адрес таблицы
    ldi ZL, low(ocr_table << 1)
    ldi ZH, high(ocr_table << 1)

    ; Добавляем смещение индекса к адресу Z
    clr r17
    add ZL, r16
    adc ZH, r17

    ; Читаем из таблицы: lpm сначала берет младший байт, затем старший
    lpm r16, Z+          ; r16 = младший байт значения
    lpm r17, Z           ; r17 = старший байт значения

    out OCR1AH, r17
    out OCR1AL, r16

    clr r16
    out TCNT1H, r16
    out TCNT1L, r16

    ret




