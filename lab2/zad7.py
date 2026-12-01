def logical_or(a, b, c):
    if a:
        return True
    if b:
        return True
    if c:
        return True
    return False


print(logical_or(0, "", False))
print(logical_or(0, 5, False))
