def check_type(value, expected_type):
    return type(value).__name__ == expected_type


print(check_type(5, "int"))
print(check_type("5", "int"))
