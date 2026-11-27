public class ValidPalindrome {
    /**
     * @param s input string
     * @return  true iff the alphanumerics mirror ignoring case
     */
    public boolean isPalindrome(String s) {
        int left = 0, right = s.length() - 1;

        while (left < right) {
            char l = s.charAt(left), r = s.charAt(right);
            if (!Character.isLetterOrDigit(l)) { left++; }          // skip invalid
            else if (!Character.isLetterOrDigit(r)) { right--; }    // skip invalid
            else if (Character.toLowerCase(l) != Character.toLowerCase(r)) {
                return false;                                       // mismatch
            } else {
                left++; right--;
            }
        }

        return true;
    }
}
