public class MultiplyStrings {
    /**
     * @param num1 first number
     * @param num2 second number
     * @return     product string
     */
    public String multiply(String num1, String num2) {
        if (num1.equals("0") || num2.equals("0")) return "0";

        int[] result = new int[num1.length() + num2.length()];

        for (int i = num1.length() - 1; i >= 0; i--) {
            for (int j = num2.length() - 1; j >= 0; j--) {
                int product = (num1.charAt(i) - '0') * (num2.charAt(j) - '0');
                int sum = product + result[i + j + 1];

                result[i + j + 1] = sum % 10;
                result[i + j] += sum / 10;
            }
        }

        StringBuilder sb = new StringBuilder();

        for (int d : result) {
            if (!(sb.length() == 0 && d == 0)) sb.append(d);
        }

        return sb.length() == 0 ? "0" : sb.toString();
    }
}
