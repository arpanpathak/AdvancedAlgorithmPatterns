public class SumOfSubarrayRanges {
    private long calculate(long[] nums, boolean forMin) {
        int n = nums.length;
        Deque<Integer> stack = new ArrayDeque<>();
        long total = 0;

        for (int i = 0; i <= n; i++) {
            long curr = i < n ? nums[i] : (forMin ? Long.MIN_VALUE : Long.MAX_VALUE);

            while (!stack.isEmpty()) {
                int top = stack.peek();
                boolean pop = forMin ? curr < nums[top] : curr > nums[top];
                if (!pop) break;

                int mid = stack.pop();
                int left = stack.isEmpty() ? -1 : stack.peek();
                total += nums[mid] * (mid - left) * (i - mid);
            }
            stack.push(i);
        }

        return total;
    }

    /**
     * @param nums input array
     * @return     sum of (max - min) over subarrays
     */
    public long subArrayRanges(int[] nums) {
        long[] arr = new long[nums.length];

        for (int i = 0; i < nums.length; i++) arr[i] = nums[i];
        return calculate(arr, true) + calculate(arr, false);
    }
}
