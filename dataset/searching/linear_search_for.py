def linear_search(values, target):
    for index in range(len(values)):
        if values[index] == target:
            return index
    return -1


print(linear_search([4, 8, 2, 7], 2))
