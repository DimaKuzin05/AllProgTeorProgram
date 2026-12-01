def custom_sorted(iterable, reverse=False):
    result = list(iterable)
    n = len(result)
    for i in range(n):
        for j in range(n - 1 - i):
            if result[j] > result[j + 1]:
                result[j], result[j + 1] = result[j + 1], result[j]
    if reverse:
        reversed_result = []
        index = len(result) - 1
        while index >= 0:
            reversed_result.append(result[index])
            index -= 1
        result = reversed_result
    return result


print(custom_sorted([3, 1, 4, 1, 5]))
print(custom_sorted([3, 1, 4], reverse=True))
