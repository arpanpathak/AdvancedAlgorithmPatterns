#include <stack>

class MinStack {
    std::stack<int> st;
    std::stack<int> minSt;                         // history of running minimums

public:
    /** @param val value to push */
    void push(int val) {
        st.push(val);
        if (minSt.empty() || val <= minSt.top()) {
            minSt.push(val);                       // new minimum (or duplicate)
        }
    }

    void pop() {
        if (!st.empty() && st.top() == minSt.top()) {
            minSt.pop();                           // the minimum itself left
        }
        st.pop();
    }

    int top() { return st.top(); }
    int getMin() { return minSt.top(); }
};
