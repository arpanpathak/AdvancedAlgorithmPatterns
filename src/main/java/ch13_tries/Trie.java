public class Trie {
    private static class TrieNode {
        TrieNode[] children = new TrieNode[26];
        boolean isWord;
    }

    private final TrieNode root = new TrieNode();

    /** @param word word to insert */
    public void insert(String word) {
        TrieNode node = root;

        for (char c : word.toCharArray()) {
            if (node.children[c - 'a'] == null) node.children[c - 'a'] = new TrieNode();
            node = node.children[c - 'a'];
        }
        node.isWord = true;                                  // mark the path as a word
    }

    /**
     * @param word word to look up
     * @return     true iff word was inserted exactly
     */
    public boolean search(String word) {
        TrieNode node = walk(word);
        return node != null && node.isWord;                  // exists as a word
    }

    /**
     * @param prefix prefix to test
     * @return      true iff some inserted word starts with prefix
     */
    public boolean startsWith(String prefix) {
        return walk(prefix) != null;                         // path exists; no isWord needed
    }

    private TrieNode walk(String s) {
        TrieNode node = root;

        for (char c : s.toCharArray()) {
            if (node.children[c - 'a'] == null) return null;
            node = node.children[c - 'a'];
        }

        return node;
    }
}
