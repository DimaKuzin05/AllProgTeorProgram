def is_between(value, low, high):
    if low <= value <= high:
        return True
    else:
        return False


print(is_between(5, 1, 10))
print(is_between(15, 1, 10))
