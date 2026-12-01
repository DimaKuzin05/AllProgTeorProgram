def convert_types(data):
    result = []
    for item in data:
        if isinstance(item, bool):
            result.append(str(item))
        elif isinstance(item, (int, float)):
            result.append(str(item))
        elif isinstance(item, str):
            try:
                result.append(int(item))
            except ValueError:
                try:
                    result.append(float(item))
                except ValueError:
                    result.append(item)
        else:
            result.append(str(item))
    return result


print(convert_types([1, "2", "hello", 3.5]))
