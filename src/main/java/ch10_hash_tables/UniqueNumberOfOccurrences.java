import java.util.*;

public class UniqueNumberOfOccurrences {
    /**
     * @param arr input array
     * @return    true iff every frequency occurs exactly once
     */
    public boolean uniqueOccurrences(int[] arr) {
        Map<Integer, Integer> count = new HashMap<>();

        for (int num : arr) count.merge(num, 1, Integer::sum);

        return count.values().stream().distinct().count() == count.size();
    }
}
