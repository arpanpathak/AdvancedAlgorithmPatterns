import java.util.HashMap;
import java.util.Map;

public class CountNumberOfBadPairs {
    public long countBadPairs(int[] nums) {
        Map<Integer, Long> freq = new HashMap<>();
        long goodPairs = 0L;

        for (int i = 0; i < nums.length; i++) {
            int key = nums[i] - i;
            long count = freq.getOrDefault(key, 0L);
            goodPairs += count;
            freq.put(key, count + 1L);
        }

        long n = nums.length;
        long totalPairs = n * (n - 1) / 2;
        return totalPairs - goodPairs;
    }
}
