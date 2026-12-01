def custom_filter(func, iterable):
    result = []
    for element in iterable:
        if func(element):
            result.append(element)
    return result


print(custom_filter(lambda x: x % 2 == 0, [1, 2, 3, 4, 5]))
