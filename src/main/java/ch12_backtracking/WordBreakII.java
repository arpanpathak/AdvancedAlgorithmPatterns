import java.util.*;

public class WordBreakII {
    private Map<Integer, List<String>> memo = new HashMap<>();

    private List<String> solve(String s, Set<String> set, int start) {
        if (memo.containsKey(start)) return memo.get(start);
        if (start == s.length()) return Arrays.asList("");

        List<String> result = new ArrayList<>();

        for (int end = start + 1; end <= s.length(); end++) {
            String word = s.substring(start, end);
            if (set.contains(word)) {
                for (String suffix : solve(s, set, end)) {
                    result.add(word + (suffix.isEmpty() ? "" : " " + suffix));
                }
            }
        }
        memo.put(start, result);
        return result;
    }

    /**
     * @param s        input string
     * @param wordDict dictionary
     * @return         all valid segmentations
     */
    public List<String> wordBreak(String s, List<String> wordDict) {
        return solve(s, new HashSet<>(wordDict), 0);
    }
}
