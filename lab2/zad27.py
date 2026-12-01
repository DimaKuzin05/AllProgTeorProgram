def power(base, exp):
    if exp == 0:
        return 1
    if exp < 0:
        result = 1
        for _ in range(-exp):
            result *= base
        return 1 / result
    result = 1
    for _ in range(exp):
        result *= base
    return result


print(power(2, 5))
print(power(3, 3))
