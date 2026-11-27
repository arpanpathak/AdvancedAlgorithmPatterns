import java.util.*;

public class UniqueNumberOfOccurrences {
    /**
     * @param arr input array
     * @return    true iff all frequencies are distinct
     */
    public boolean uniqueOccurrences(int[] arr) {
        Map<Integer, Integer> count = new HashMap<>();

        for (int num : arr) count.put(num, count.getOrDefault(num, 0) + 1);

        return new HashSet<>(count.values()).size() == count.size();
    }
}
