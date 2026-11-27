import java.util.*;

public class ProductOfLastKNumbers {
    private final List<Integer> prefix = new ArrayList<>();
    {
        prefix.add(1);
    }

    /**
     * @param num number to append
     */
    public void add(int num) {
        if (num == 0) {
            prefix.clear();
            prefix.add(1);
        } else {
            prefix.add(prefix.get(prefix.size() - 1) * num);
        }
    }

    /**
     * @param k window size
     * @return  product of the last k numbers
     */
    public int getProduct(int k) {
        if (k >= prefix.size()) return 0;
        return prefix.get(prefix.size() - 1) / prefix.get(prefix.size() - k - 1);
    }
}
