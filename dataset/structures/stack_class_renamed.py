class Stack:
    def __init__(self):
        self.data = []

    def push(self, element):
        self.data.append(element)

    def pop(self):
        if len(self.data) == 0:
            return None
        return self.data.pop()


holder = Stack()
holder.push(10)
holder.push(20)
print(holder.pop())
