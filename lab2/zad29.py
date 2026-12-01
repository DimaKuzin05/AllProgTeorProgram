def factorial(n):
    if n < 0:
        raise ValueError("Факториал отрицательного числа не определён")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


print(factorial(5))
print(factorial(0))
