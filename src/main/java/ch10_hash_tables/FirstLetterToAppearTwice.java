public class FirstLetterToAppearTwice {
    /**
     * @param s input string
     * @return  first repeated letter
     */
    public char repeatedCharacter(String s) {
        int bits = 0;

        for (char c : s.toCharArray()) {
            int bit = 1 << (c - 'a');

            if ((bits & bit) != 0) return c;
            bits |= bit;
        }

        return ' ';
    }
}
