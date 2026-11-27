public class LengthOfLastWord {
    /**
     * @param s input string
     * @return  length of the last word
     */
    public int lengthOfLastWord(String s) {
        int i = s.length() - 1, len = 0;

        while (i >= 0 && s.charAt(i) == ' ') i--;
        while (i >= 0 && s.charAt(i) != ' ') { len++; i--; }
        return len;
    }
}
