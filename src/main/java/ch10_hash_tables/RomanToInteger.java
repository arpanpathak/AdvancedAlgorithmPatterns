import java.util.*;

public class RomanToInteger {
    private static final Map<Character, Integer> VALUES = Map.of(
        'I', 1, 'V', 5, 'X', 10, 'L', 50, 'C', 100, 'D', 500, 'M', 1000);

    /**
     * @param s a valid Roman numeral
     * @return  the integer value
     */
    public int romanToInt(String s) {
        int sum = 0;
        int prev = 0;

        for (int i = s.length() - 1; i >= 0; i--) {    // right to left
            int cur = VALUES.get(s.charAt(i));
            if (cur >= prev) sum += cur;               // normal: add
            else sum -= cur;                           // subtractive: subtract
            prev = cur;
        }

        return sum;
    }
}
