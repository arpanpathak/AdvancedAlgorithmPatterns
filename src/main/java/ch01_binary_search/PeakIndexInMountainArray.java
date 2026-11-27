public class PeakIndexInMountainArray {
    /**
     * @param arr a mountain array (strictly increases then strictly decreases)
     * @return    the index of the single peak
     */
    public int peakIndexInMountainArray(int[] arr) {
        int left = 0, right = arr.length - 1;

        while (left <= right) {
            int mid = left + (right - left) / 2;
            if (arr[mid + 1] > arr[mid]) {
                left = mid + 1;       // still rising -> peak is to the right
            } else {
                right = mid - 1;      // falling -> peak is at or left of mid
            }
        }

        return left;
    }
}
