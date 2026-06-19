class Queue:
    def __init__(self):
        self.items = []

    def enqueue(self, value):
        self.items.append(value)

    def dequeue(self):
        if not self.items:
            return None
        return self.items.pop(0)


queue = Queue()
queue.enqueue(10)
queue.enqueue(20)
print(queue.dequeue())
