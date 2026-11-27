import java.util.*;

public class FirstUniqueCharacter {
    /**
     * @param s input string
     * @return  index of the first character that appears exactly once, -1 if none
     */
    public int firstUniqChar(String s) {
        int[] count = new int[26];                     // lowercase alphabet

        for (char c : s.toCharArray()) count[c - 'a']++;

        for (int i = 0; i < s.length(); i++) {
            if (count[s.charAt(i) - 'a'] == 1) return i;   // first index with count 1
        }

        return -1;
    }
}
