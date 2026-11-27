import java.util.*;

public class AlienDictionary {
    private static final int NOT = 0, VISITING = 1, DONE = 2;

    /**
     * @param words words sorted by the alien alphabet
     * @return      a valid letter order, or "" if inconsistent
     */
    public String alienOrder(String[] words) {
        Map<Character, Set<Character>> graph = new HashMap<>();
        Map<Character, Integer> state = new HashMap<>();

        for (String w : words) {
            for (char c : w.toCharArray()) {
                graph.putIfAbsent(c, new HashSet<>());
                state.putIfAbsent(c, NOT);
            }
        }

        for (int i = 1; i < words.length; i++) {
            String a = words[i - 1], b = words[i];
            if (a.startsWith(b) && a.length() > b.length()) return "";   // prefix contradiction

            for (int j = 0; j < Math.min(a.length(), b.length()); j++) {
                if (a.charAt(j) != b.charAt(j)) {
                    graph.get(a.charAt(j)).add(b.charAt(j));   // a[j] before b[j]
                    break;
                }
            }
        }

        StringBuilder result = new StringBuilder();

        for (char c : state.keySet()) {
            if (state.get(c) == NOT && !dfs(c, graph, state, result)) return "";
        }

        return result.toString();
    }

    private boolean dfs(char node, Map<Character, Set<Character>> graph,
                        Map<Character, Integer> state, StringBuilder result) {
        if (state.get(node) == VISITING) return false;      // cycle
        if (state.get(node) == DONE) return true;

        state.put(node, VISITING);

        for (char next : graph.get(node)) {
            if (!dfs(next, graph, state, result)) return false;
        }
        state.put(node, DONE);
        result.append(node);                                 // post-order
        return true;
    }
}
