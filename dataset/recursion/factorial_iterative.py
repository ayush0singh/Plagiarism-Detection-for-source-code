def factorial(number):
    result = 1
    current = 2
    while current <= number:
        result *= current
        current += 1
    return result


print(factorial(5))
