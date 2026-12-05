MOV 10, R2       ; R2 = 100 (десятичное)

count:
MOV R2, R0       ; передать число в R0
SYSTEM 12         ; вывести число в десятичной системе
CMP 0, R2        ; проверить, дошли ли до нуля
JZ house         ; если да — перейти к домику
SUB 1, R2        ; уменьшить счётчик
JMP count        ; повторить цикл

house:
MOV 0180, R0
OUT R0, P0
MOV 03C0, R0
OUT R0, P1
MOV 07E0, R0
OUT R0, P2
MOV 0FF0, R0
OUT R0, P3
MOV 0C30, R0
OUT R0, P4
OUT R0, P5
OUT R0, P6
MOV 0FF0, R0
OUT R0, P7

STOP

