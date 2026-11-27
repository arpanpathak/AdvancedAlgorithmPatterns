import java.util.*;

public class AutocompleteSystem {
    private static class TrieNode {
        Map<Character, TrieNode> children = new TreeMap<>();   // sorted: lexicographic tie-break
        int hotness;
        boolean isSentence;
    }

    private final TrieNode root = new TrieNode();
    private final StringBuilder prefix = new StringBuilder();

    /** @param sentences history sentences @param times usage counts */
    public AutocompleteSystem(String[] sentences, int[] times) {
        for (int i = 0; i < sentences.length; i++) append(sentences[i], times[i]);
    }

    private void append(String word, int hotness) {
        TrieNode node = root;

        for (char c : word.toCharArray()) node = node.children.computeIfAbsent(c, k -> new TrieNode());
        node.isSentence = true;
        node.hotness += hotness;                             // accumulate usage
    }

    /**
     * @param c next typed character ('#' commits and resets)
     * @return  top-3 suggestions for the prefix built so far
     */
    public List<String> input(char c) {
        if (c == '#') {                                      // commit the sentence and reset
            append(prefix.toString(), 1);
            prefix.setLength(0);
            return List.of();
        }

        prefix.append(c);
        List<Map.Entry<String, Integer>> candidates = new ArrayList<>();

        TrieNode node = root;

        for (char ch : prefix.toString().toCharArray()) {
            node = node.children.get(ch);
            if (node == null) return List.of();              // no sentences with this prefix
        }
        collect(node, prefix.toString(), candidates);        // gather (sentence, hotness)

        candidates.sort((a, b) -> b.getValue() != a.getValue()
                ? b.getValue() - a.getValue()                // hotness descending
                : a.getKey().compareTo(b.getKey()));         // lexicographic tie-break
        return candidates.stream().limit(3).map(Map.Entry::getKey).toList();
    }

    private void collect(TrieNode node, String sentence, List<Map.Entry<String, Integer>> out) {
        if (node.isSentence) out.add(Map.entry(sentence, node.hotness));
        for (Map.Entry<Character, TrieNode> e : node.children.entrySet()) {
            collect(e.getValue(), sentence + e.getKey(), out);
        }
    }
}
