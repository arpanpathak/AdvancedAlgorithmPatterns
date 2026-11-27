public class ReverseWordsInAString {
    /**
     * @param s input string with words separated by spaces
     * @return  the words in reverse order, single-spaced
     */
    public String reverseWords(String s) {
        String[] words = s.trim().split("\\s+");       // regex: one or more spaces
        StringBuilder sb = new StringBuilder();

        for (int i = words.length - 1; i >= 0; i--) {  // walk the word list backward
            sb.append(words[i]);
            if (i > 0) sb.append(' ');
        }

        return sb.toString();
    }
}
