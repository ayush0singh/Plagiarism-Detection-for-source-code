def count_lines(file_name):
    with open(file_name, "r", encoding="utf-8") as handle:
        return len(handle.readlines())


print("line counter ready")
