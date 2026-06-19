def fibonacci(n):
    print("call", n)
    if n <= 1:
        return n
    first = fibonacci(n - 1)
    second = fibonacci(n - 2)
    return first + second


print(fibonacci(6))
