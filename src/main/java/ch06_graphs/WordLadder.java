import java.util.*;

public class WordLadder {
    /**
     * @param beginWord starting word of the chain
     * @param endWord   target word
     * @param wordList  dictionary of allowed intermediate words
     * @return          shortest chain length (words in the sequence), 0 if impossible
     */
    public int ladderLength(String beginWord, String endWord, List<String> wordList) {
        Set<String> wordSet = new HashSet<>(wordList);
        if (!wordSet.contains(endWord)) return 0;

        Queue<Map.Entry<String, Integer>> queue = new LinkedList<>();
        queue.offer(new AbstractMap.SimpleEntry<>(beginWord, 1));

        while (!queue.isEmpty()) {
            Map.Entry<String, Integer> state = queue.poll();
            String current = state.getKey();
            int level = state.getValue();

            char[] chars = current.toCharArray();

            for (int i = 0; i < chars.length; i++) {
                char original = chars[i];

                for (char c = 'a'; c <= 'z'; c++) {
                    chars[i] = c;
                    String next = new String(chars);

                    if (next.equals(endWord)) return level + 1;
                    if (wordSet.remove(next)) {
                        queue.offer(new AbstractMap.SimpleEntry<>(next, level + 1));
                    }
                }
                chars[i] = original;
            }
        }

        return 0;
    }
}
