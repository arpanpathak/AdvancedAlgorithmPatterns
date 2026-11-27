public class LongestSubstringWithoutRepeatingCharacters {
    /**
     * @param s input string
     * @return  length of the longest substring with no repeated characters
     */
    public int lengthOfLongestSubstring(String s) {
        int[] lastIndex = new int[256];
        Arrays.fill(lastIndex, -1);
        int max = 0, start = 0;

        for (int i = 0; i < s.length(); i++) {
            start = Math.max(start, lastIndex[s.charAt(i)] + 1);   // jump past the repeat
            max = Math.max(max, i - start + 1);
            lastIndex[s.charAt(i)] = i;            // remember for the future
        }

        return max;
    }
}
