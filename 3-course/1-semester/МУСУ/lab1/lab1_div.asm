.include "C:\VMLAB\include\m16def.inc"

; =============================================
; Векторы прерываний
; =============================================
jmp INITIAL
jmp A_PRESS      ; INT0 - A (-100 Гц)
jmp B_PRESS      ; INT1 - B (+100 Гц)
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
jmp C_PRESS      ; INT2 - C (старт/стоп)
jmp 0
jmp 0
jmp 0
jmp 0

.def current_freq = r18   ; частота в сотнях Гц (10 = 1000 Гц)
.def state        = r19
.def tempL        = r16
.def tempH        = r17

; =============================================
INITIAL:
    ldi tempL, low(RAMEND)
    out SPL, tempL
    ldi tempL, high(RAMEND)
    out SPH, tempL

    ; Кнопки
    cbi DDRD, 2
    cbi DDRD, 3
    cbi DDRB, 2
    sbi PORTD, 2
    sbi PORTD, 3
    sbi PORTB, 2

    sbi DDRD, 5                 ; PD5 = OC1A - выход

    ldi current_freq, 10        ; старт 1000 Гц
    ldi state, 1

    ; Timer1: CTC + Toggle OC1A
    ldi tempL, (1<<COM1A0)
    ldi tempH, (1<<WGM12)
    out TCCR1A, tempL
    out TCCR1B, tempH

    rcall SET_FREQ_FROM_CURRENT

    ; Прерывания по спаду
    ldi tempL, (1<<ISC01)|(1<<ISC11)
    out MCUCR, tempL
    clr tempL
    out MCUCSR, tempL

    ldi tempL, (1<<INT0)|(1<<INT1)|(1<<INT2)
    out GICR, tempL

    ; Запуск таймера (предделитель 1)
    ldi tempL, (1<<WGM12)|(1<<CS10)
    out TCCR1B, tempL

    sei

MAIN_LOOP:
    rjmp MAIN_LOOP

; =============================================
SET_FREQ_FROM_CURRENT:
    push tempL
    push tempH
    push r20
    push r21

    ; OCR1A = (500000 / f) - 1  >  5000 / current_freq - 1
    ldi tempL, low(5000)
    ldi tempH, high(5000)

    mov r20, current_freq
    clr r21

    rcall DIVIDE_16_8

    subi tempL, 1
    sbci tempH, 0

    out OCR1AH, tempH
    out OCR1AL, tempL

    pop r21
    pop r20
    pop tempH
    pop tempL
    ret

; =============================================
DIVIDE_16_8:
    push r22
    push r23
    clr r22
    ldi r23, 16

DIV_LOOP:
    lsl tempL
    rol tempH
    rol r22
    cp r22, r20
    brlo DIV_NO_SUB
    sub r22, r20
    inc tempL
DIV_NO_SUB:
    dec r23
    brne DIV_LOOP

    pop r23
    pop r22
    ret

; =============================================
A_PRESS:                        ; Уменьшить на 100 Гц
    cpi current_freq, 1         ; теперь минимум 100 Гц
    breq A_END
    dec current_freq
    rcall SET_FREQ_FROM_CURRENT
A_END:
    reti

B_PRESS:                        ; Увеличить на 100 Гц
    cpi current_freq, 200       ; максимум 20000 Гц
    breq B_END
    inc current_freq
    rcall SET_FREQ_FROM_CURRENT
B_END:
    reti

C_PRESS:
    tst state
    breq START_TIMER

STOP_TIMER:
    clr state
    ldi tempL, (1<<WGM12)
    out TCCR1B, tempL
    reti

START_TIMER:
    ldi state, 1
    ldi tempL, (1<<WGM12)|(1<<CS10)
    out TCCR1B, tempL
    reti
