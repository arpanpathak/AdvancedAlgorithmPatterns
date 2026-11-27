import java.util.*;

public class LongestConsecutiveSequence {
    /**
     * @param nums unsorted integer array
     * @return     length of the longest run of consecutive integers
     */
    public int longestConsecutive(int[] nums) {
        Set<Integer> set = new HashSet<>();

        for (int x : nums) set.add(x);

        int maxLength = 0;

        for (int x : nums) {
            if (set.contains(x - 1)) continue;   // x is mid-run: skip, its start will count it

            int length = 1;

            while (set.contains(x + length)) length++;   // extend the run forward
            maxLength = Math.max(maxLength, length);
        }

        return maxLength;
    }
}
