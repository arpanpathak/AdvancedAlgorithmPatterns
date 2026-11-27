import java.util.*;

public class PartitionLabels {
    /**
     * @param s input string
     * @return  partition lengths
     */
    public List<Integer> partitionLabels(String s) {
        int[] last = new int[26];

        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;

        List<Integer> result = new ArrayList<>();
        int start = 0, maxLast = 0;

        for (int i = 0; i < s.length(); i++) {
            maxLast = Math.max(maxLast, last[s.charAt(i) - 'a']);

            if (i == maxLast) {
                result.add(i - start + 1);
                start = i + 1;
            }
        }

        return result;
    }
}
