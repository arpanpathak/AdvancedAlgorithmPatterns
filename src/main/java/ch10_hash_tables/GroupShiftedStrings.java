import java.util.*;

public class GroupShiftedStrings {
    /**
     * @param strings input strings
     * @return        groups of shift-equivalent strings
     */
    public List<List<String>> groupStrings(String[] strings) {
        Map<String, List<String>> map = new HashMap<>();

        for (String s : strings) {
            String key = getKey(s);
            map.computeIfAbsent(key, k -> new ArrayList<>()).add(s);
        }

        return new ArrayList<>(map.values());
    }

    private String getKey(String s) {
        StringBuilder sb = new StringBuilder();

        for (int i = 1; i < s.length(); i++) {
            int gap = (s.charAt(i) - s.charAt(i - 1) + 26) % 26;
            sb.append(gap).append('#');
        }

        return sb.toString();
    }
}
