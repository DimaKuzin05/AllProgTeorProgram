def if_elif_else_chain(x):
    if x > 0:
        return "positive"
    elif x < 0:
        return "negative"
    else:
        return "zero"


print(if_elif_else_chain(5))
print(if_elif_else_chain(-3))
print(if_elif_else_chain(0))
