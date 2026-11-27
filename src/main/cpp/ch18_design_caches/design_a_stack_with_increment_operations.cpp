#include <vector>

class CustomStack {
    std::vector<int> stack;
    std::vector<int> increments;
    int top = -1;

public:
    /** @param maxSize capacity */
    CustomStack(int maxSize) : stack(maxSize), increments(maxSize) {}

    /** @param x element to push (ignored when full) */
    void push(int x) {
        if (top + 1 < (int)stack.size()) stack[++top] = x;
    }

    /** @return the popped value (with any pending increments), or -1 when empty */
    int pop() {
        if (top == -1) return -1;
        int value = stack[top] + increments[top];
        if (top > 0) increments[top - 1] += increments[top];   // carry to the element below
        increments[top] = 0;                                   // reset
        top--;
        return value;
    }

    /** @param k apply to the bottom k elements  @param val amount to add */
    void increment(int k, int val) {
        int limit = std::min(k, top + 1) - 1;
        if (limit >= 0) increments[limit] += val;              // one write covers the bottom k
    }
};
