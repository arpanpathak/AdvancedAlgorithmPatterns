import java.util.*;

public class LongestStringChain {
    /**
     * @param words input words
     * @return      longest chain length
     */
    public int longestStrChain(String[] words) {
        Arrays.sort(words, (a, b) -> a.length() - b.length());
        Map<String, Integer> dp = new HashMap<>();
        int best = 1;

        for (String word : words) {
            int cur = 1;

            for (int i = 0; i < word.length(); i++) {
                String prev = word.substring(0, i) + word.substring(i + 1);
                cur = Math.max(cur, dp.getOrDefault(prev, 0) + 1);
            }
            dp.put(word, cur);
            best = Math.max(best, cur);
        }

        return best;
    }
}
