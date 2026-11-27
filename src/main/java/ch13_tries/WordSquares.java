import java.util.*;

public class WordSquares {
    private static class TrieNode {
        Map<Character, TrieNode> children = new HashMap<>();
        List<Integer> wordIndices = new ArrayList<>();   // words passing through this node
    }

    private String[] words;

    /**
     * @param words unique words of equal length
     * @return      all word squares
     */
    public List<List<String>> wordSquares(String[] words) {
        this.words = words;
        TrieNode root = new TrieNode();

        for (int i = 0; i < words.length; i++) {          // build the index trie
            TrieNode node = root;

            for (char c : words[i].toCharArray()) {
                node = node.children.computeIfAbsent(c, k -> new TrieNode());
                node.wordIndices.add(i);                 // every prefix-node remembers this word
            }
        }

        List<List<String>> result = new ArrayList<>();

        for (String word : words) {
            backtrack(new ArrayList<>(List.of(word)), root, result);
        }

        return result;
    }

    private void backtrack(List<String> square, TrieNode root, List<List<String>> result) {
        int size = square.size();
        if (size == words[0].length()) {                 // all rows chosen: a valid square
            result.add(new ArrayList<>(square));
            return;
        }

        StringBuilder prefix = new StringBuilder();      // the column of chosen rows

        for (int i = 0; i < size; i++) prefix.append(square.get(i).charAt(size));

        TrieNode node = root;

        for (char c : prefix.toString().toCharArray()) {
            node = node.children.get(c);
            if (node == null) return;                    // no word fits: prune
        }

        for (int idx : node.wordIndices) {
            square.add(words[idx]);
            backtrack(square, root, result);
            square.remove(square.size() - 1);            // undo
        }
    }
}
