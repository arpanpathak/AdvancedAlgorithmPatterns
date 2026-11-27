public class GreatestCommonDivisorOfStrings {
    /**
     * @param str1 first string
     * @param str2 second string
     * @return     largest common divisor string
     */
    public String gcdOfStrings(String str1, String str2) {
        if (!(str1 + str2).equals(str2 + str1)) return "";

        int g = gcd(str1.length(), str2.length());
        return str1.substring(0, g);
    }

    private int gcd(int a, int b) {
        return b == 0 ? a : gcd(b, a % b);
    }
}
