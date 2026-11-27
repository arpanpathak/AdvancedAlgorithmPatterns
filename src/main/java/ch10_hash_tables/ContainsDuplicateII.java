import java.util.*;

public class ContainsDuplicateII {
    /**
     * @param nums input array
     * @param k    max allowed distance between equal values
     * @return     true iff some value repeats within distance k
     */
    public boolean containsNearbyDuplicate(int[] nums, int k) {
        Map<Integer, Integer> map = new HashMap<>();    // value -> most recent index

        for (int i = 0; i < nums.length; i++) {
            Integer prev = map.get(nums[i]);
            if (prev != null && i - prev <= k) return true;
            map.put(nums[i], i);
        }

        return false;
    }
}
