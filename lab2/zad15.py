def custom_round(number, ndigits):
    factor = 10 ** ndigits
    scaled = number * factor
    if scaled >= 0:
        rounded = int(scaled + 0.5)
    else:
        rounded = -int(-scaled + 0.5)
    return rounded / factor


print(custom_round(3.14159, 2))
print(custom_round(2.5, 0))
