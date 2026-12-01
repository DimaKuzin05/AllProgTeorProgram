def logical_and(a, b, c):
    if a:
        if b:
            if c:
                return True
    return False


print(logical_and(True, 5, "x"))
print(logical_and(True, 0, "x"))
