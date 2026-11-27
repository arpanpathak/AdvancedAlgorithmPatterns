#include <iterator>

template <typename It>
class PeekingIterator {
    It inner;                  // wrapped iterator
    typename std::iterator_traits<It>::value_type next;
    bool hasNextValue;

    void refill() {
        if (inner != It{}) {   // (for this design: check the inner's validity / end)
            next = *inner;
            hasNextValue = true;
            ++inner;
        } else {
            hasNextValue = false;
        }
    }

public:
    explicit PeekingIterator(It it) : inner(it) { refill(); }   // prime the buffer

    /** @return the next element WITHOUT advancing the iterator */
    typename std::iterator_traits<It>::value_type peek() const { return next; }

    /** @return the next element and advance */
    typename std::iterator_traits<It>::value_type next() {
        auto v = next;
        refill();                                    // refill the buffer
        return v;
    }

    /** @return true iff there is a next element */
    bool hasNext() const { return hasNextValue; }
};
