public class FindMinimumInRotatedSortedArray {
    /**
     * @param nums the rotated sorted array (distinct values)
     * @return     the minimum element
     */
    public int findMin(int[] nums) {
        int left = 0, right = nums.length - 1;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (nums[mid] > nums[right]) {
                left = mid + 1;          // mid is in the big left run
            } else {
                right = mid;             // mid is in the small right run
            }
        }

        return nums[left];
    }
}
