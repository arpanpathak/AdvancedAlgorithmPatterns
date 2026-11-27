import java.util.*;

public class UniqueLength3PalindromicSubsequences {
    /**
     * @param s input string
     * @return  count of distinct length-3 palindromes
     */
    public int countPalindromicSubsequence(String s) {
        int[] first = new int[26], last = new int[26];
        Arrays.fill(first, -1);

        for (int i = 0; i < s.length(); i++) {
            int idx = s.charAt(i) - 'a';
            if (first[idx] == -1) first[idx] = i;
            last[idx] = i;
        }

        int count = 0;

        for (int c = 0; c < 26; c++) {
            if (first[c] == -1) continue;

            Set<Character> middles = new HashSet<>();

            for (int i = first[c] + 1; i < last[c]; i++) {
                middles.add(s.charAt(i));
            }
            count += middles.size();
        }

        return count;
    }
}
