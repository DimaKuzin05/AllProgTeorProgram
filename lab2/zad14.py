def binary_representation(n):
    if n == 0:
        return "0"
    sign = "-" if n < 0 else ""
    n = -n if n < 0 else n
    digits = ""
    while n > 0:
        digits = str(n % 2) + digits
        n //= 2
    return sign + digits


print(binary_representation(10))
print(binary_representation(0))
