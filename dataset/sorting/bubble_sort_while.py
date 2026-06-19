def bubble_sort(sequence):
    arr = sequence[:]
    end = len(arr) - 1
    while end > 0:
        index = 0
        while index < end:
            if arr[index] > arr[index + 1]:
                arr[index], arr[index + 1] = arr[index + 1], arr[index]
            index += 1
        end -= 1
    return arr


print(bubble_sort([5, 2, 9, 1, 3]))
