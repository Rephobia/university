mov @d,r0
mov 0,r1
mov 5,r2
loop:
add (r0),r1
add 2,r0
sub 1,r2
jnz loop
stop
d:
data 1
data 2
data 3
data 4
data 5

