import java.util.*;

public class WordBreak {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        boolean endOfWord;
    }

    /**
     * @param s       string to segment
     * @param wordDict dictionary of allowed words
     * @return        true iff s can be split into dictionary words
     */
    public boolean wordBreak(String s, List<String> wordDict) {
        TrieNode root = new TrieNode();

        for (String w : wordDict) {                        // build the trie
            TrieNode node = root;

            for (char c : w.toCharArray()) {
                node.children.computeIfAbsent(c, k -> new TrieNode());
                node = node.children.get(c);
            }
            node.endOfWord = true;
        }

        Map<Integer, Boolean> dp = new HashMap<>();
        dp.put(s.length(), true);                          // empty suffix: yes

        return canSegment(0, s, root, dp);
    }

    private boolean canSegment(int i, String s, TrieNode root, Map<Integer, Boolean> dp) {
        if (dp.containsKey(i)) return dp.get(i);           // memoized

        TrieNode node = root;

        for (int j = i; j < s.length(); j++) {
            node = node.children.get(s.charAt(j));
            if (node == null) break;                       // no word can start here
            if (node.endOfWord && canSegment(j + 1, s, root, dp)) {
                dp.put(i, true);
                return true;
            }
        }
        dp.put(i, false);
        return false;
    }
}
