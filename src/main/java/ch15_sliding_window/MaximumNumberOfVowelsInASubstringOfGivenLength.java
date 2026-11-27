public class MaximumNumberOfVowelsInASubstringOfGivenLength {
    private static final String VOWELS = "aeiou";

    /**
     * @param s input string
     * @param k window length
     * @return  max vowels in any k-substring
     */
    public int maxVowels(String s, int k) {
        int count = 0, best = 0;

        for (int i = 0; i < s.length(); i++) {
            if (VOWELS.indexOf(s.charAt(i)) >= 0) count++;

            if (i >= k - 1) {
                best = Math.max(best, count);
                if (VOWELS.indexOf(s.charAt(i - k + 1)) >= 0) count--;
            }
        }

        return best;
    }
}
