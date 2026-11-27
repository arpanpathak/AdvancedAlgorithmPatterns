public class StringToIntegerAtoi {
    /**
     * @param s input string
     * @return  parsed integer (clamped)
     */
    public int myAtoi(String s) {
        int sign = 1, number = 0, i = 0;

        while (i < s.length() && s.charAt(i) == ' ') i++;

        if (i < s.length() && (s.charAt(i) == '+' || s.charAt(i) == '-')) {
            sign = s.charAt(i) == '-' ? -1 : 1;
            i++;
        }

        while (i < s.length() && Character.isDigit(s.charAt(i))) {
            int digit = s.charAt(i) - '0';

            if (number > Integer.MAX_VALUE / 10 ||
                (number == Integer.MAX_VALUE / 10 && digit > Integer.MAX_VALUE % 10)) {
                return sign == 1 ? Integer.MAX_VALUE : Integer.MIN_VALUE;
            }
            number = number * 10 + digit;
            i++;
        }

        return sign * number;
    }
}
