#include <deque>
#include <string>

class RemoveKDigits {
public:
    /**
     * @param num digit string (no leading zeros)
     * @param k   how many digits to remove
     * @return    smallest number obtainable after removing k digits
     */
    std::string removeKdigits(std::string num, int k) {
        if (k >= (int)num.size()) return "0";

        std::string st;                        // kept digits; increasing invariant
        int remaining = k;

        for (char c : num) {
            while (remaining > 0 && !st.empty() && st.back() > c) {
                remaining--;                   // pop larger kept digits
                st.pop_back();
            }
            st.push_back(c);
        }

        if (remaining > 0) st.resize(st.size() - remaining);   // trim increasing tail

        int start = 0;

        while (start < (int)st.size() && st[start] == '0') start++;  // strip leading zeros
        std::string result = st.substr(start);
        return result.empty() ? "0" : result;
    }
};
