def count_lines(name):
    total = 0
    print("opening file")
    with open(name, "r", encoding="utf-8") as data:
        for _line in data:
            total += 1
    print("closing file")
    return total


print("line counter ready")
