#include <stack>
#include <utility>

class OnlineStockSpan {
    std::stack<std::pair<int, int>> stack;    // {price, span}

public:
    /**
     * @param price today's price
     * @return      consecutive days with price <= today's
     */
    int next(int price) {
        int span = 1;

        while (!stack.empty() && stack.top().first <= price) {
            span += stack.top().second;
            stack.pop();
        }

        stack.push({price, span});
        return span;
    }
};
