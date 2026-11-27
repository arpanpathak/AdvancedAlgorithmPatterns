class MyCircularQueue:
    def __init__(self, k: int):
        self.queue = [0] * k
        self.front = self.rear = self.size = 0

    def en_queue(self, value: int) -> bool:
        if self.is_full():
            return False
        self.queue[self.rear] = value
        self.rear = (self.rear + 1) % len(self.queue)
        self.size += 1
        return True

    def de_queue(self) -> bool:
        if self.is_empty():
            return False
        self.front = (self.front + 1) % len(self.queue)
        self.size -= 1
        return True

    def front(self) -> int:
        return self.queue[self.front]

    def rear(self) -> int:
        return self.queue[(self.rear - 1) % len(self.queue)]

    def is_empty(self) -> bool:
        return self.size == 0

    def is_full(self) -> bool:
        return self.size == len(self.queue)
