def compound_operations(a, b):
    results = []

    x = a
    x += b
    results.append(x)

    x = a
    x -= b
    results.append(x)

    x = a
    x *= b
    results.append(x)

    x = a
    x /= b
    results.append(x)

    x = a
    x //= b
    results.append(x)

    x = a
    x %= b
    results.append(x)

    x = a
    x **= b
    results.append(x)

    return results


print(compound_operations(10, 3))
