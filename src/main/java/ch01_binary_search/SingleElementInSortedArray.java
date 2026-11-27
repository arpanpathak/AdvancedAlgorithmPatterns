public class SingleElementInSortedArray {
    /**
     * @param nums the sorted array where every value repeats twice except one
     * @return     the value that appears exactly once
     */
    public int singleNonDuplicate(int[] nums) {
        int low = 0, high = nums.length - 1;

        while (low < high) {
            int mid = low + (high - low) / 2;
            if (mid % 2 == 1) mid--;               // make mid even
            if (nums[mid] == nums[mid + 1]) {
                low = mid + 2;                     // pair intact -> right side
            } else {
                high = mid;                        // pair broken -> at or left
            }
        }

        return nums[low];
    }
}
