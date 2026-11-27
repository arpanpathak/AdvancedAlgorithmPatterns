public class ValidNumber {
    /**
     * @param s input string
     * @return  true iff a valid number
     */
    public boolean isNumber(String s) {
        boolean hasNum = false, hasDot = false, hasE = false, digitsAfterE = false;
        s = s.trim();

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);

            if (Character.isDigit(c)) {
                hasNum = true;
                digitsAfterE = true;
            } else if (c == '.') {
                if (hasDot || hasE) return false;
                hasDot = true;
            } else if (c == 'e' || c == 'E') {
                if (hasE || !hasNum) return false;
                hasE = true;
                digitsAfterE = false;
            } else if (c == '+' || c == '-') {
                if (i > 0 && s.charAt(i - 1) != 'e' && s.charAt(i - 1) != 'E') return false;
            } else {
                return false;
            }
        }

        return hasNum && digitsAfterE;
    }
}
