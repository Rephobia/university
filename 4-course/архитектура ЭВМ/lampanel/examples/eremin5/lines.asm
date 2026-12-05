system 0
GL:
mov FFFF,r0
out r0,p3
out r0,p4
VL_left:
mov C000,r0
out r0,p0
out r0,p1
out r0,p2
VL_right:
mov 3,r0
out r0,p5
out r0,p6
out r0,p7
stop


