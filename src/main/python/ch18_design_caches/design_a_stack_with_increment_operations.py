class CustomStack:
    """@param max_size: capacity"""

    def __init__(self, max_size: int):
        self.stack = []
        self.inc = [0] * max_size
        self.max_size = max_size

    def push(self, x: int) -> None:
        """@param x: element to push (ignored when full)"""
        if len(self.stack) < self.max_size:
            self.stack.append(x)

    def pop(self) -> int:
        """@return: the popped value (with any pending increments), or -1 when empty"""
        if not self.stack:
            return -1
        i = len(self.stack) - 1
        value = self.stack.pop() + self.inc[i]
        if i > 0:
            self.inc[i - 1] += self.inc[i]      # carry the increment to the element below
        self.inc[i] = 0                         # reset after applying
        return value

    def increment(self, k: int, val: int) -> None:
        """@param k: apply to the bottom k elements  @param val: amount to add"""
        limit = min(k, len(self.stack)) - 1
        if limit >= 0:
            self.inc[limit] += val              # one write covers the bottom k
