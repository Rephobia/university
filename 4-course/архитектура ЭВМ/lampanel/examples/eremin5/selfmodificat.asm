system 0
mov @loop,r1
and FFF0,(r1)
mov 8001,r2
mov 8,r3
loop:
out r2,p0
add 1,(r1)
sub 1,r3
jnz loop
stop
