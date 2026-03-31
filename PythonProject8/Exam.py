def f(x, y):
    return x**2+ 2*y**2 +x*y
from sympy import symbols, diff

x, y = symbols('x y')
f_expr = x**2+ 2*y**2 +x*y

# Gradient
f_x = diff(f_expr, x)
f_y = diff(f_expr, y)

print("f_x =", f_x)
print("f_y =", f_y)

import numpy as np
import matplotlib.pyplot as plt


def j(beta):
    """j(β) = β² - 4β + 1"""
    return beta ** 2 - 4 * beta + 1


def gradient_j(beta):
    """dj/dβ = 2β - 4"""
    return 2 * beta - 4


def descente_gradient(beta0, alpha, n_iter=20):
    """Descente de gradient simple"""
    beta = beta0
    historique = [beta]

    for i in range(n_iter):
        beta = beta - alpha * gradient_j(beta)
        historique.append(beta)

    return historique









