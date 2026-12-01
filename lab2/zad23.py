def custom_reversed(sequence):
    result = []
    index = len(sequence) - 1
    while index >= 0:
        result.append(sequence[index])
        index -= 1
    return result


print(custom_reversed([1, 2, 3, 4]))
