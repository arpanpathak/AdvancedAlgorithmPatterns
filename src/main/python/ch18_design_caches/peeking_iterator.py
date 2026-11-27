class PeekingIterator:
    """@param iterator: the iterator to wrap"""

    def __init__(self, iterator):
        self.inner = iterator
        self._next = next(iterator, None)     # prime the buffer (None = exhausted)

    def peek(self):
        """@return: the next element WITHOUT advancing the iterator"""
        return self._next                     # read the buffer, don't advance

    def next(self):
        """@return: the next element and advance"""
        current = self._next
        self._next = next(self.inner, None)   # refill the buffer
        return current

    def has_next(self):
        """@return: true iff there is a next element"""
        return self._next is not None         # the buffer IS the answer
