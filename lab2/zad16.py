def find_max_min(numbers):
    if not numbers:
        return (None, None)
    max_value = numbers[0]
    min_value = numbers[0]
    for value in numbers:
        if value > max_value:
            max_value = value
        if value < min_value:
            min_value = value
    return (max_value, min_value)


print(find_max_min([3, 7, 1, 9, 2]))
