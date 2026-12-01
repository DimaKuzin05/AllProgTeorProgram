def all_true(iterable):
    for item in iterable:
        if not item:
            return False
    return True


print(all_true([1, 2, 3]))
print(all_true([1, 0, 3]))
