import java.util.*;

public class OnlineStockSpan {
    private final Deque<int[]> stack = new ArrayDeque<>();   // {price, span}

    /**
     * @param price today's price
     * @return      consecutive days with price <= today's
     */
    public int next(int price) {
        int span = 1;

        while (!stack.isEmpty() && stack.peek()[0] <= price) {
            span += stack.pop()[1];
        }

        stack.push(new int[]{price, span});
        return span;
    }
}
