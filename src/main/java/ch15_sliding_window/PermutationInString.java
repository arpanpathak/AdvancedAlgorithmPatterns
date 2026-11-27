public class PermutationInString {
    /**
     * @param s1 the pattern (letters to match)
     * @param s2 the string to search
     * @return   true iff s2 has a window that is a permutation of s1
     */
    public boolean checkInclusion(String s1, String s2) {
        int[] target = new int[26];
        int[] window = new int[26];

        for (char c : s1.toCharArray()) target[c - 'a']++;

        for (int i = 0; i < s2.length(); i++) {
            window[s2.charAt(i) - 'a']++;
            if (i >= s1.length()) {
                window[s2.charAt(i - s1.length()) - 'a']--;   // leave the window
            }
            if (Arrays.equals(target, window)) return true;   // anagram window found
        }

        return false;
    }
}
