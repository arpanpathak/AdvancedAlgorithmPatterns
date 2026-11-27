#include <vector>

// NestedInteger interface (problem-defined):
//   bool isInteger(); int getInteger(); vector<NestedInteger>& getList();

class NestedIterator {
    std::vector<NestedInteger> stack;

    void pushReverse(const std::vector<NestedInteger>& list) {
        for (auto it = list.rbegin(); it != list.rend(); ++it) stack.push_back(*it);
    }

public:
    /** @param nestedList the nested list to flatten */
    NestedIterator(std::vector<NestedInteger>& nestedList) { pushReverse(nestedList); }

    /** @return the next integer (hasNext guarantees the top is an integer) */
    int next() {
        int v = stack.back().getInteger();
        stack.pop_back();
        return v;
    }

    /** @return true iff another integer remains; expands nested lists on demand */
    bool hasNext() {
        while (!stack.empty() && !stack.back().isInteger()) {
            auto list = stack.back().getList();
            stack.pop_back();
            pushReverse(list);
        }

        return !stack.empty();
    }
};
