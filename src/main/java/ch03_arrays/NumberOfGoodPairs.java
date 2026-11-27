import java.util.*;

public class NumberOfGoodPairs {
    /**
     * @param nums input array
     * @return     number of equal pairs
     */
    public int numIdenticalPairs(int[] nums) {
        int pairs = 0;
        Map<Integer, Integer> counts = new HashMap<>();

        for (int num : nums) {
            int count = counts.getOrDefault(num, 0);
            pairs += count;
            counts.put(num, count + 1);
        }

        return pairs;
    }
}
