import java.util.*;

public class FindDifferenceOfTwoArrays {
    /**
     * @param nums1 first array
     * @param nums2 second array
     * @return      [only in 1, only in 2]
     */
    public List<List<Integer>> findDifference(int[] nums1, int[] nums2) {
        Set<Integer> s1 = new HashSet<>();
        Set<Integer> s2 = new HashSet<>();

        for (int n : nums1) s1.add(n);
        for (int n : nums2) s2.add(n);

        List<List<Integer>> result = new ArrayList<>();
        result.add(new ArrayList<>(s1));
        result.add(new ArrayList<>(s2));
        result.get(0).removeAll(s2);
        result.get(1).removeAll(s1);
        return result;
    }
}
