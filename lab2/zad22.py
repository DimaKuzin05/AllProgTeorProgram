def custom_zip(list1, list2):
    result = []
    for i in range(min(len(list1), len(list2))):
        result.append((list1[i], list2[i]))
    return result


print(custom_zip([1, 2, 3], ['a', 'b', 'c']))
