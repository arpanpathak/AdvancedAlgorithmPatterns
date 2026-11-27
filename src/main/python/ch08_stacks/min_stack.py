class MinStack:
    """@param val: value to push"""

    def __init__(self):
        self.stack = []
        self.min_stack = []                      # history of running minimums

    def push(self, val: int) -> None:
        self.stack.append(val)
        if not self.min_stack or val <= self.min_stack[-1]:
            self.min_stack.append(val)           # new minimum (or duplicate)

    def pop(self) -> None:
        if self.stack.pop() == self.min_stack[-1]:
            self.min_stack.pop()                 # the minimum itself left

    def top(self) -> int:
        return self.stack[-1]

    def get_min(self) -> int:
        return self.min_stack[-1]
