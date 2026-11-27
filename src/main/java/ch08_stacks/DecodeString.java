public class DecodeString {
    private int index = 0;

    /**
     * @param s encoded string
     * @return  decoded string
     */
    public String decodeString(String s) {
        StringBuilder result = new StringBuilder();

        while (index < s.length() && s.charAt(index) != ']') {
            char ch = s.charAt(index);
            if (!Character.isDigit(ch)) {            // plain character: copy it
                result.append(ch);
                index++;
            } else {                                 // digit: parse k, recurse into the brackets
                int k = 0;

                while (index < s.length() && Character.isDigit(s.charAt(index))) {
                    k = k * 10 + (s.charAt(index++) - '0');
                }
                index++;                             // skip '['
                String nested = decodeString(s);     // recursively decode the inside
                index++;                             // skip ']'

                result.append(nested.repeat(k));
            }
        }

        return result.toString();
    }
}
