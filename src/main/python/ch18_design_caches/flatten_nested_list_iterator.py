class NestedIterator:
    """@param nested_list: the nested list to flatten"""

    def __init__(self, nested_list):
        self.stack = list(reversed(nested_list))   # reversed so the first item is on top

    def next(self) -> int:
        """@return: the next integer (hasNext guarantees the top is an integer)"""
        return self.stack.pop().get_integer()

    def has_next(self) -> bool:
        """@return: true iff another integer remains; expands nested lists on demand"""

        while self.stack and not self.stack[-1].is_integer():
            nested = self.stack.pop().get_list()
            self.stack.extend(reversed(nested))    # push in reverse to preserve order

        return bool(self.stack)
