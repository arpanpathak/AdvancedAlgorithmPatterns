import java.util.*;

public class DegreeOfAnArray {
    /**
     * @param nums input array
     * @return     smallest subarray with the array's degree
     */
    public int findShortestSubArray(int[] nums) {
        Map<Integer, Integer> first = new HashMap<>();
        Map<Integer, Integer> count = new HashMap<>();
        int degree = 0, length = 0;

        for (int i = 0; i < nums.length; i++) {
            first.putIfAbsent(nums[i], i);
            int freq = count.getOrDefault(nums[i], 0) + 1;
            count.put(nums[i], freq);

            if (freq > degree) {
                degree = freq;
                length = i - first.get(nums[i]) + 1;
            } else if (freq == degree) {
                length = Math.min(length, i - first.get(nums[i]) + 1);
            }
        }

        return length;
    }
}
