import java.util.Arrays;

public class SecondGreatestNumber {
    public Integer secondGreatestNumber(int[] digits) {
        Arrays.sort(digits);

        // Reverse in place to obtain descending order.
        for (int l = 0, r = digits.length - 1; l < r; l++, r--) {
            int tmp = digits[l];
            digits[l] = digits[r];
            digits[r] = tmp;
        }

        for (int i = digits.length - 1; i >= 1; i--) {
            if (digits[i] < digits[i - 1]) {
                int tmp = digits[i];
                digits[i] = digits[i - 1];
                digits[i - 1] = tmp;

                int value = 0;

                for (int d : digits) {
                    value = value * 10 + d;
                }

                return value;
            }
        }

        return null;
    }
}
