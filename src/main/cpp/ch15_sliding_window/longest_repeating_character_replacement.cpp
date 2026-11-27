#include <string>
#include <vector>

class LongestRepeatingCharacterReplacement {
public:
    /**
     * @param s input string (uppercase letters)
     * @param k replacements allowed
     * @return  longest substring that can be made uniform with <= k replacements
     */
    int characterReplacement(std::string s, int k) {
        std::vector<int> count(26, 0);
        int left = 0, maxCount = 0, best = 0;

        for (int right = 0; right < (int)s.size(); right++) {
            count[s[right] - 'A']++;
            maxCount = std::max(maxCount, count[s[right] - 'A']);

            if (right - left + 1 - maxCount > k) {     // window not fixable: shrink once
                count[s[left] - 'A']--;
                left++;
            }
            best = std::max(best, right - left + 1);
        }

        return best;
    }
};
