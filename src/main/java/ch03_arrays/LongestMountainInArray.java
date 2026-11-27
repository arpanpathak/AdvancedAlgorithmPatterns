public class LongestMountainInArray {
    /**
     * @param arr input array
     * @return    longest mountain length
     */
    public int longestMountain(int[] arr) {
        int best = 0, i = 1;

        while (i < arr.length - 1) {
            if (arr[i - 1] < arr[i] && arr[i] > arr[i + 1]) {
                int left = i - 1, right = i + 1;

                while (left > 0 && arr[left - 1] < arr[left]) left--;
                while (right < arr.length - 1 && arr[right] > arr[right + 1]) right++;

                best = Math.max(best, right - left + 1);
                i = right;
            } else {
                i++;
            }
        }

        return best;
    }
}
