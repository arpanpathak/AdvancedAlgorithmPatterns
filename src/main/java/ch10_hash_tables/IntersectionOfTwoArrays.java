import java.util.*;

public class IntersectionOfTwoArrays {
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      distinct common values
     */
    public int[] intersection(int[] nums1, int[] nums2) {
        Set<Integer> first = new HashSet<>();

        for (int num : nums1) first.add(num);

        Set<Integer> result = new HashSet<>();

        for (int num : nums2) {
            if (first.contains(num)) result.add(num);
        }

        int[] out = new int[result.size()];
        int i = 0;

        for (int num : result) out[i++] = num;
        return out;
    }
}
