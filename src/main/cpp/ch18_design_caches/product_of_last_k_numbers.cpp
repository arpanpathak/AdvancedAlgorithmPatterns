#include <vector>

class ProductOfLastKNumbers {
    std::vector<int> prefix{1};

public:
    /**
     * @param num number to append
     */
    void add(int num) {
        if (num == 0) {
            prefix.clear();
            prefix.push_back(1);
        } else {
            prefix.push_back(prefix.back() * num);
        }
    }

    /**
     * @param k window size
     * @return  product of the last k numbers
     */
    int getProduct(int k) {
        if (k >= (int)prefix.size()) return 0;
        return prefix.back() / prefix[prefix.size() - k - 1];
    }
};
