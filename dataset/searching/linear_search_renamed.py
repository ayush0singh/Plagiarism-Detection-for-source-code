def linear_search(data, wanted):
    for pointer, value in enumerate(data):
        if value == wanted:
            return pointer
    return -1


print(linear_search([4, 8, 2, 7], 2))
