import java.util.*;

public class WordBreakII {
    /**
     * @param s        the string to segment
     * @param wordDict dictionary words
     * @return         all sentences formed by valid segmentations
     */
    public List<String> wordBreak(String s, List<String> wordDict) {
        Set<String> set = new HashSet<>(wordDict);
        List<String> result = new ArrayList<>();
        backtrack(s, 0, new StringBuilder(), set, result);
        return result;
    }

    private void backtrack(String s, int i, StringBuilder cur, Set<String> set, List<String> result) {
        if (i == s.length()) {
            result.add(cur.toString().trim());
            return;
        }

        for (int j = i; j < s.length(); j++) {
            String prefix = s.substring(i, j + 1);
            if (set.contains(prefix)) {
                int len = cur.length();
                cur.append(prefix).append(' ');
                backtrack(s, j + 1, cur, set, result);
                cur.setLength(len);                       // undo
            }
        }
    }
}
