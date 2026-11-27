import random

class LinkedListRandomNode:
    def __init__(self, head):
        self.head = head

    def get_random(self) -> int:
        count = 0
        result = 0
        ptr = self.head

        while ptr:
            count += 1
            if random.randint(0, count - 1) == 0:
                result = ptr.val
            ptr = ptr.next

        return result
