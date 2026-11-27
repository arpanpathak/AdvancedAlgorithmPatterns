public class IntegerToEnglishWords {
    private static final String[] LESS20 = {"", "One", "Two", "Three", "Four", "Five", "Six",
        "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen",
        "Sixteen", "Seventeen", "Eighteen", "Nineteen"};
    private static final String[] TENS = {"", "", "Twenty", "Thirty", "Forty", "Fifty",
        "Sixty", "Seventy", "Eighty", "Ninety"};
    private static final String[] THOUSANDS = {"", "Thousand", "Million", "Billion"};

    /**
     * @param num non-negative integer
     * @return    English words representation
     */
    public String numberToWords(int num) {
        if (num == 0) return "Zero";

        StringBuilder result = new StringBuilder();
        int i = 0;

        while (num > 0) {
            if (num % 1000 != 0) {
                result.insert(0, dfs(num % 1000) + " " + THOUSANDS[i] + " ");
            }
            num /= 1000;
            i++;
        }

        return result.toString().trim();
    }

    private String dfs(int num) {
        if (num == 0) return "";
        if (num < 20) return LESS20[num];
        if (num < 100) return (TENS[num / 10] + " " + LESS20[num % 10]).trim();
        return (LESS20[num / 100] + " Hundred " + dfs(num % 100)).trim();
    }
}
