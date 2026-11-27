import java.util.*;

public class NestedIterator implements Iterator<Integer> {
    private final Deque<NestedInteger> stack = new ArrayDeque<>();

    /** @param nestedList the nested list to flatten */
    public NestedIterator(List<NestedInteger> nestedList) {
        for (int i = nestedList.size() - 1; i >= 0; i--) stack.push(nestedList.get(i));
    }

    /** @return the next integer (hasNext guarantees the top is an integer) */
    @Override
    public Integer next() {
        return stack.pop().getInteger();
    }

    /** @return true iff another integer remains; expands nested lists on demand */
    @Override
    public boolean hasNext() {
        while (!stack.isEmpty() && !stack.peek().isInteger()) {
            List<NestedInteger> list = stack.pop().getList();

            for (int i = list.size() - 1; i >= 0; i--) stack.push(list.get(i));
        }

        return !stack.isEmpty();
    }
}
