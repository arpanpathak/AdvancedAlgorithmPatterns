import java.util.*;

public class SearchSuggestionSystem {
    private static class TrieNode {
        Map<Character, TrieNode> children = new TreeMap<>();   // sorted: lexicographic order
        boolean isWord;
    }

    private final TrieNode root = new TrieNode();

    private void insert(String word) {
        TrieNode node = root;

        for (char c : word.toCharArray()) node = node.children.computeIfAbsent(c, k -> new TrieNode());
        node.isWord = true;
    }

    private List<String> search(String prefix) {
        List<String> results = new ArrayList<>();
        TrieNode node = root;

        for (char c : prefix.toCharArray()) {
            node = node.children.get(c);
            if (node == null) return results;
        }
        collect(node, prefix, results);                      // subtree DFS
        return results;
    }

    private void collect(TrieNode node, String prefix, List<String> results) {
        if (node.isWord) results.add(prefix);                // this path is a word
        for (Map.Entry<Character, TrieNode> e : node.children.entrySet()) {
            collect(e.getValue(), prefix + e.getKey(), results);
        }
    }

    /**
     * @param products   product catalog
     * @param searchWord typed character by character
     * @return           top-3 lexicographic matches for each prefix of searchWord
     */
    public List<List<String>> suggestedProducts(String[] products, String searchWord) {
        for (String p : products) insert(p);

        List<List<String>> result = new ArrayList<>();
        StringBuilder prefix = new StringBuilder();

        for (char c : searchWord.toCharArray()) {
            prefix.append(c);
            result.add(search(prefix.toString()).stream().limit(3).toList());
        }

        return result;
    }
}
