def linear_search(numbers, value):
    print("checking list")
    answer = -1
    for i in range(len(numbers)):
        if numbers[i] == value:
            answer = i
            break
    print("finished")
    return answer


print(linear_search([4, 8, 2, 7], 2))
