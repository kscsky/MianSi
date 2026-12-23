# LoRA · 一层的可训练参数量
m,n,r = 1000,1000,8
base = m*n
extra = m*r + r*n
print(f"{extra/base:.1%}")
