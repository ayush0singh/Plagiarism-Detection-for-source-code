def gcd(a, b):
    first = a
    second = b
    while second != 0:
        first, second = second, first % second
    return first


print(gcd(54, 24))
