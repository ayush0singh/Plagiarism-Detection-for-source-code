def linear_search(items, target):
    index = 0
    while index < len(items):
        if items[index] == target:
            return index
        index += 1
    return -1


print(linear_search([4, 8, 2, 7], 2))
