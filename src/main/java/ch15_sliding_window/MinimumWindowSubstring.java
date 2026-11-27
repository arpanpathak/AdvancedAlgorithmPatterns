import java.util.*;

public class MinimumWindowSubstring {
    /**
     * @param s source string
     * @param t target characters
     * @return  minimum window of s containing all of t
     */
    public String minWindow(String s, String t) {
        Map<Character, Integer> target = new HashMap<>();

        for (char c : t.toCharArray()) target.merge(c, 1, Integer::sum);

        Map<Character, Integer> window = new HashMap<>();
        int left = 0, formed = 0, minLen = Integer.MAX_VALUE, bestL = -1, bestR = -1;

        for (int right = 0; right < s.length(); right++) {
            char c = s.charAt(right);
            window.merge(c, 1, Integer::sum);
            if (window.get(c).equals(target.get(c))) formed++;   // crossed the target

            while (formed == target.size()) {
                if (right - left + 1 < minLen) {
                    minLen = right - left + 1;
                    bestL = left; bestR = right;
                }
                char out = s.charAt(left);
                if (window.get(out).equals(target.get(out))) formed--;   // fell below
                window.merge(out, -1, Integer::sum);
                left++;
            }
        }

        return bestL == -1 ? "" : s.substring(bestL, bestR + 1);
    }
}
