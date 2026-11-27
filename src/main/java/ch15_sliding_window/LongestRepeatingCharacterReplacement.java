public class LongestRepeatingCharacterReplacement {
    /**
     * @param s input string (uppercase letters)
     * @param k replacements allowed
     * @return  longest substring that can be made uniform with <= k replacements
     */
    public int characterReplacement(String s, int k) {
        int[] count = new int[26];
        int left = 0, maxCount = 0, best = 0;

        for (int right = 0; right < s.length(); right++) {
            int c = s.charAt(right) - 'A';
            count[c]++;
            maxCount = Math.max(maxCount, count[c]);

            if (right - left + 1 - maxCount > k) {     // window not fixable: shrink once
                count[s.charAt(left) - 'A']--;
                left++;
            }
            best = Math.max(best, right - left + 1);
        }

        return best;
    }
}
