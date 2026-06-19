def append_log(file_name, message):
    with open(file_name, "a", encoding="utf-8") as handle:
        handle.write(message + "\n")


print("log helper ready")
