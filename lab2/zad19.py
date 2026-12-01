def custom_enumerate(sequence, start=0):
    result = []
    index = start
    for element in sequence:
        result.append((index, element))
        index += 1
    return result


print(custom_enumerate(['a', 'b', 'c'], start=1))
