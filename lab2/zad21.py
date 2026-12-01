def custom_map(func, iterable):
    result = []
    for element in iterable:
        result.append(func(element))
    return result


print(custom_map(lambda x: x * 2, [1, 2, 3]))
