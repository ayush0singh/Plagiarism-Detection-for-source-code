def bubble_sort(values):
    items = values[:]
    for outer in range(len(items)):
        for inner in range(0, len(items) - outer - 1):
            if items[inner] > items[inner + 1]:
                items[inner], items[inner + 1] = items[inner + 1], items[inner]
    return items


numbers = [5, 2, 9, 1, 3]
print(bubble_sort(numbers))
