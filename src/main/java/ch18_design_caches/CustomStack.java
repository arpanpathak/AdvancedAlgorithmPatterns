public class CustomStack {
    private final int[] stack;
    private final int[] increments;
    private int top = -1;

    /** @param maxSize capacity */
    public CustomStack(int maxSize) {
        stack = new int[maxSize];
        increments = new int[maxSize];
    }

    /** @param x element to push (ignored when full) */
    public void push(int x) {
        if (top + 1 < stack.length) stack[++top] = x;
    }

    /** @return the popped value (with any pending increments), or -1 when empty */
    public int pop() {
        if (top == -1) return -1;
        int value = stack[top] + increments[top];
        if (top > 0) increments[top - 1] += increments[top];   // carry to the element below
        increments[top] = 0;                                   // reset
        top--;
        return value;
    }

    /** @param k apply to the bottom k elements  @param val amount to add */
    public void increment(int k, int val) {
        int limit = Math.min(k, top + 1) - 1;
        if (limit >= 0) increments[limit] += val;              // one write covers the bottom k
    }
}
