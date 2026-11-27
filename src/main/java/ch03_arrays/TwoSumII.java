public class TwoSumII {
    /**
     * @param numbers the 1-indexed sorted array
     * @param target  the sum to find
     * @return        the 1-based indices [i, j] of the two numbers, or empty if none
     */
    public int[] twoSum(int[] numbers, int target) {
        int start = 0, end = numbers.length - 1;

        while (start < end) {
            int sum = numbers[start] + numbers[end];
            if (sum == target) return new int[]{start + 1, end + 1};
            if (sum < target) start++;
            else end--;
        }

        return new int[0];
    }
}
