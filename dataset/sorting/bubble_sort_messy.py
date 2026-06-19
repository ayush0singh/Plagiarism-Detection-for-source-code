def bubble_sort(a):
    b = a[:]
    print("sorting started")
    for i in range(len(b)):
        for j in range(len(b) - i - 1):
            if b[j] > b[j + 1]:
                temp = b[j]
                b[j] = b[j + 1]
                b[j + 1] = temp
    print("done")
    return b


nums = [5, 2, 9, 1, 3]
print(bubble_sort(nums))
