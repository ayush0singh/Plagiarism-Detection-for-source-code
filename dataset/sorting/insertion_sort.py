def insertion_sort(values):
    items = values[:]
    for index in range(1, len(items)):
        key = items[index]
        pointer = index - 1
        while pointer >= 0 and items[pointer] > key:
            items[pointer + 1] = items[pointer]
            pointer -= 1
        items[pointer + 1] = key
    return items


print(insertion_sort([5, 2, 9, 1, 3]))
