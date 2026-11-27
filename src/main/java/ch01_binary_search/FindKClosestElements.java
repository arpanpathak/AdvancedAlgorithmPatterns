import java.util.*;

public class FindKClosestElements {
    /**
     * @param arr the sorted array to search in
     * @param k   the number of closest elements to return
     * @param x   the target value to be close to
     * @return    the k closest elements, in sorted order
     */
    public List<Integer> findClosestElements(int[] arr, int k, int x) {
        int left = 0, right = arr.length - k;

        while (left < right) {
            int mid = left + (right - left) / 2;
            if (x - arr[mid] > arr[mid + k] - x) {
                left = mid + 1;          // right edge is closer -> shift window right
            } else {
                right = mid;             // keep window at or left of mid
            }
        }
        List<Integer> result = new ArrayList<>();

        for (int i = left; i < left + k; i++) result.add(arr[i]);
        return result;
    }
}
