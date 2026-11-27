public class StringCompression {
    /**
     * @param chars character array
     * @return      compressed length (chars mutated in place)
     */
    public int compress(char[] chars) {
        int write = 0, i = 0;

        while (i < chars.length) {
            char ch = chars[i];
            int count = 0;

            while (i < chars.length && chars[i] == ch) { i++; count++; }

            chars[write++] = ch;
            if (count > 1) {
                for (char d : Integer.toString(count).toCharArray()) chars[write++] = d;
            }
        }

        return write;
    }
}
