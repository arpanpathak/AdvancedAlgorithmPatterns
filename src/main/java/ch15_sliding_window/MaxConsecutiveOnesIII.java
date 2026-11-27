public class MaxConsecutiveOnesIII {
    /**
     * @param nums binary array
     * @param k    flips allowed
     * @return     longest subarray with at most k zeros
     */
    public int longestOnes(int[] nums, int k) {
        int left = 0, right = 0, budget = k;

        while (right < nums.length) {
            if (nums[right++] == 0) budget--;      // entering a zero spends the budget

            if (budget < 0) {                      // over budget: drop the leftmost element
                budget += 1 - nums[left++];        // +1 if it was a zero (refund), +0 if a one
            }
        }

        return right - left;                       // the window never shrank below the max
    }
}
