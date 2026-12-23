# L05 RoPE 旋转位置编码
# 什么是 RoPE？为什么它能用绝对编码的方式算出相对位置？

from math import cos, sin
def rope2d(v, pos, theta=0.5):
    a = pos * theta
    return [v[0]*cos(a) - v[1]*sin(a), v[0]*sin(a) + v[1]*cos(a)]
dot = lambda u, v: round(sum(a*b for a, b in zip(u, v)), 4)

q, k = [1.0, 0.5], [0.6, 0.8]
s_3_5 = dot(rope2d(q, 3), rope2d(k, 5))
s_8_10 = dot(rope2d(q, 8), rope2d(k, 10))
s_3_9 = dot(rope2d(q, 3), rope2d(k, 9))
print(s_3_5, s_8_10, s_3_5 == s_8_10, s_3_9)
