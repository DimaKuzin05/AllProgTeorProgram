def any_true(iterable):
    for item in iterable:
        if item:
            return True
    return False


print(any_true([0, "", False]))
print(any_true([0, 5, False]))
