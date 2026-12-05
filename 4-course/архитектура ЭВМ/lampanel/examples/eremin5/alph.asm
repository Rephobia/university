mov 41,r0
mov @d,r1
loop:
movb r0,(r1)
add 1,r0
add 1,r1
cmp 5b,r0
jnz loop
stop
d:

