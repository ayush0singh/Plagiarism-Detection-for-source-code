def copy_file(source_name, target_name):
    with open(source_name, "r", encoding="utf-8") as source:
        content = source.read()
    with open(target_name, "w", encoding="utf-8") as target:
        target.write(content)


print("copy helper ready")
