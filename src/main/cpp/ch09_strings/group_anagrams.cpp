#include <string>
#include <unordered_map>
#include <vector>

class GroupAnagrams {
public:
    /**
     * @param strs array of words
     * @return     words grouped by anagram class
     */
    std::vector<std::vector<std::string>> groupAnagrams(std::vector<std::string>& strs) {
        std::unordered_map<std::string, std::vector<std::string>> map;

        for (auto& word : strs) {
            int count[26] = {0};

            for (char c : word) count[c - 'a']++;

            std::string key;                             // canonical form: counts concatenated

            for (int c : count) key += std::to_string(c) + "#";
            map[key].push_back(word);
        }

        std::vector<std::vector<std::string>> result;

        for (auto& [_, bucket] : map) result.push_back(bucket);
        return result;
    }
};
