import java.util.*;

public class IsomorphicStrings {
    /** @param s input string */
    private String encode(String s) {
        Map<Character, Integer> map = new HashMap<>();
        StringBuilder sb = new StringBuilder();
        int code = 0;

        for (char c : s.toCharArray()) {
            if (!map.containsKey(c)) map.put(c, code++);   // first sighting gets a fresh code
            sb.append(map.get(c)).append(' ');
        }

        return sb.toString();
    }

    /**
     * @param s first string
     * @param t second string
     * @return  true iff the strings have identical substitution patterns
     */
    public boolean isIsomorphic(String s, String t) {
        return encode(s).equals(encode(t));
    }
}
