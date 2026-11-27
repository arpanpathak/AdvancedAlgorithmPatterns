public class StringCompressionIII {
    /**
     * @param word input string
     * @return     9-capped run-length encoding
     */
    public String compressedString(String word) {
        StringBuilder sb = new StringBuilder();
        int i = 0;

        while (i < word.length()) {
            char ch = word.charAt(i);
            int count = 0;

            while (i < word.length() && word.charAt(i) == ch && count < 9) {
                i++;
                count++;
            }

            sb.append(count).append(ch);
        }

        return sb.toString();
    }
}
