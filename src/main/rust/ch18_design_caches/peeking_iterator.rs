struct PeekingIterator<I: Iterator> {
    inner: I,
    next: Option<I::Item>,                    // the buffered "next"
}

impl<I: Iterator> PeekingIterator<I> {
    /// @param iter the iterator to wrap
    fn new(mut iter: I) -> Self {
        PeekingIterator { next: iter.next(), inner: iter }   // prime the buffer
    }

    /// @return the next element WITHOUT advancing the iterator
    fn peek(&self) -> Option<&I::Item> {
        self.next.as_ref()                    // read the buffer, don't advance
    }

    /// @return the next element and advance
    fn next(&mut self) -> Option<I::Item> {
        let current = self.next.take();
        self.next = self.inner.next();        // refill the buffer
        current
    }

    /// @return true iff there is a next element
    fn has_next(&self) -> bool {
        self.next.is_some()                   // the buffer IS the answer
    }
}
