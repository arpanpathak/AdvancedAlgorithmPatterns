public class ValidAnagram {
    /**
     * @param s first string
     * @param t second string
     * @return  true iff t is an anagram of s
     */
    public boolean isAnagram(String s, String t) {
        if (s.length() != t.length()) return false;

        int[] count = new int[26];

        for (int i = 0; i < s.length(); i++) {
            count[s.charAt(i) - 'a']++;      // s contributes +1
            count[t.charAt(i) - 'a']--;      // t contributes -1
        }

        for (int c : count) if (c != 0) return false;
        return true;
    }
}
