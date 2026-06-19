def count_words(file_name):
    with open(file_name, "r", encoding="utf-8") as handle:
        text = handle.read()
    words = text.split()
    return len(words)


print("word counter ready")
