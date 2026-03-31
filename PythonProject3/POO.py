
def f
print("f_x =", f_x)
print("f_y =", f_y)(x, y):

    return x**2 + x*y + y**2 - 4*x - 6*y

from sympy import symbols, diff
x, y = symbols('x y')
f_expr = x**2 + x*y + y**2 - 4*x - 6*y

# Gradient
f_x = diff(f_expr, x)
f_y = diff(f_expr, y)


















