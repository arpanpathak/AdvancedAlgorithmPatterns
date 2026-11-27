import java.util.*;

public class LargestNumber {
    /**
     * @param nums non-negative integers
     * @return     the largest number formed by arranging them, as a string
     */
    public String largestNumber(int[] nums) {
        String[] strs = new String[nums.length];

        for (int i = 0; i < nums.length; i++) strs[i] = String.valueOf(nums[i]);

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        Arrays.sort(strs, (a, b) -> (b + a).compareTo(a + b));

        if (strs[0].equals("0")) return "0";     // all elements were zero
        return String.join("", strs);
    }
}
