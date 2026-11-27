import java.util.*;

public class WordDictionary {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        boolean isEnd;
    }

    private final TrieNode root = new TrieNode();

    /** @param word word to add (lowercase) */
    public void addWord(String word) {
        TrieNode node = root;

        for (char c : word.toCharArray()) {
            node = node.children.computeIfAbsent(c, k -> new TrieNode());
        }
        node.isEnd = true;
    }

    /**
     * @param word pattern to match ('.' matches any letter)
     * @return     true iff some added word matches the pattern
     */
    public boolean search(String word) {
        return dfs(0, root, word);
    }

    private boolean dfs(int index, TrieNode node, String word) {
        if (index == word.length()) return node.isEnd;      // whole pattern consumed

        char c = word.charAt(index);
        if (c == '.') {                                     // wildcard: branch
            for (TrieNode child : node.children.values()) {
                if (dfs(index + 1, child, word)) return true;
            }

            return false;
        }
        TrieNode next = node.children.get(c);
        return next != null && dfs(index + 1, next, word);  // normal character: walk
    }
}
