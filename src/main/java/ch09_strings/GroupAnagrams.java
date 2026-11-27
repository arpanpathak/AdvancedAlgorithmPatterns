import java.util.*;

public class GroupAnagrams {
    /**
     * @param strs array of words
     * @return     words grouped by anagram class
     */
    public List<List<String>> groupAnagrams(String[] strs) {
        Map<String, List<String>> map = new HashMap<>();

        for (String word : strs) {
            int[] count = new int[26];

            for (char c : word.toCharArray()) count[c - 'a']++;

            StringBuilder key = new StringBuilder();     // canonical form: "1#2#0#..."

            for (int c : count) key.append(c).append('#');
            map.computeIfAbsent(key.toString(), k -> new ArrayList<>()).add(word);
        }

        return new ArrayList<>(map.values());
    }
}
