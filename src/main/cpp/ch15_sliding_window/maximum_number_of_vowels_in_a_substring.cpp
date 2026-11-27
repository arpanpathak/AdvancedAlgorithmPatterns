#include <string>
#include <algorithm>

class MaximumNumberOfVowelsInASubstringOfGivenLength {
public:
    /**
     * @param s input string
     * @param k window length
     * @return  max vowels in any k-substring
     */
    int maxVowels(std::string s, int k) {
        auto isVowel = [](char c) { return c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u'; };

        int count = 0, best = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            if (isVowel(s[i])) count++;

            if (i >= k - 1) {
                best = std::max(best, count);
                if (isVowel(s[i - k + 1])) count--;
            }
        }

        return best;
    }
};
