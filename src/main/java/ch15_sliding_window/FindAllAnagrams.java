import java.util.*;

public class FindAllAnagrams {
    /**
     * @param s haystack string
     * @param p anagram pattern
     * @return  start indices of p-anagram windows
     */
    public List<Integer> findAnagrams(String s, String p) {
        List<Integer> result = new ArrayList<>();
        if (s.length() < p.length()) return result;

        int[] pCount = new int[26], sCount = new int[26];

        for (int i = 0; i < p.length(); i++) {
            pCount[p.charAt(i) - 'a']++;
            sCount[s.charAt(i) - 'a']++;
        }

        for (int i = p.length(); i <= s.length(); i++) {
            if (Arrays.equals(pCount, sCount)) result.add(i - p.length());

            if (i < s.length()) {
                sCount[s.charAt(i) - 'a']++;
                sCount[s.charAt(i - p.length()) - 'a']--;
            }
        }

        return result;
    }
}
