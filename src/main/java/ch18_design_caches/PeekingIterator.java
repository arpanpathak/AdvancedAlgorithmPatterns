import java.util.Iterator;

public class PeekingIterator implements Iterator<Integer> {
    private final Iterator<Integer> inner;
    private Integer next;                          // the buffered "next"

    /** @param iterator the iterator to wrap */
    public PeekingIterator(Iterator<Integer> iterator) {
        inner = iterator;
        if (inner.hasNext()) next = inner.next();  // prime the buffer
    }

    /** @return the next element WITHOUT advancing the iterator */
    public Integer peek() {
        return next;                               // read the buffer, don't advance
    }

    /** @return the next element and advance */
    @Override
    public Integer next() {
        Integer current = next;
        next = inner.hasNext() ? inner.next() : null;   // refill the buffer
        return current;
    }

    /** @return true iff there is a next element */
    @Override
    public boolean hasNext() {
        return next != null;                       // the buffer IS the answer
    }
}
