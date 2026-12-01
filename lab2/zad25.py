def sum_digits(n):
    n = -n if n < 0 else n
    total = 0
    while n > 0:
        total += n % 10
        n //= 10
    return total


print(sum_digits(1234))
print(sum_digits(99))
