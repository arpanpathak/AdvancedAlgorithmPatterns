#include <vector>
#include <string>

class FindAllAnagrams {
public:
    /**
     * @param s haystack string
     * @param p anagram pattern
     * @return  start indices of p-anagram windows
     */
    std::vector<int> findAnagrams(std::string s, std::string p) {
        std::vector<int> result;
        if (s.size() < p.size()) return result;

        int pCount[26] = {0}, sCount[26] = {0};

        for (int i = 0; i < (int)p.size(); i++) {
            pCount[p[i] - 'a']++;
            sCount[s[i] - 'a']++;
        }

        for (int i = p.size(); i <= (int)s.size(); i++) {
            if (std::equal(pCount, pCount + 26, sCount)) result.push_back(i - p.size());

            if (i < (int)s.size()) {
                sCount[s[i] - 'a']++;
                sCount[s[i - p.size()] - 'a']--;
            }
        }

        return result;
    }
};
