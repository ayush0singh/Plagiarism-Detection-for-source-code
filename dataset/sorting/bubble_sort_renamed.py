def bubble_sort(data):
    result = data[:]
    for pass_index in range(len(result)):
        for position in range(0, len(result) - pass_index - 1):
            if result[position] > result[position + 1]:
                result[position], result[position + 1] = result[position + 1], result[position]
    return result


sample = [5, 2, 9, 1, 3]
print(bubble_sort(sample))
