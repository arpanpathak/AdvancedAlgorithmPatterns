import java.util.*;

public class CountWordsWithAGivenPrefix {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        int prefixCount = 0;                            // words passing through this node
    }

    /**
     * @param words  word list
     * @param prefix prefix to count
     * @return       number of words with the given prefix
     */
    public int prefixCount(String[] words, String prefix) {
        TrieNode root = new TrieNode();

        for (String word : words) {
            TrieNode node = root;

            for (char c : word.toCharArray()) {
                node = node.children.computeIfAbsent(c, k -> new TrieNode());
                node.prefixCount++;                     // this word passes through here
            }
        }

        TrieNode node = root;

        for (char c : prefix.toCharArray()) {
            node = node.children.get(c);
            if (node == null) return 0;                 // prefix absent
        }

        return node.prefixCount;
    }
}
