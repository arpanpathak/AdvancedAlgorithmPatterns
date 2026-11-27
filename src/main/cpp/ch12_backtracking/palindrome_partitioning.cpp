#include <string>
#include <vector>

class PalindromePartitioning {
    bool isPalindrome(const std::string& s, int l, int r) {
        while (l < r) {
            if (s[l++] != s[r--]) return false;
        }

        return true;
    }

    void dfs(int start, const std::string& s, std::vector<std::string>& path,
             std::vector<std::vector<std::string>>& result) {
        if (start == (int)s.size()) {                // every character consumed: complete
            result.push_back(path);
            return;
        }

        for (int end = start; end < (int)s.size(); end++) {
            if (isPalindrome(s, start, end)) {       // only extend with palindromic pieces
                path.push_back(s.substr(start, end - start + 1));
                dfs(end + 1, s, path, result);
                path.pop_back();                     // undo
            }
        }
    }

public:
    /**
     * @param s input string
     * @return  all partitions of s into palindromic substrings
     */
    std::vector<std::vector<std::string>> partition(std::string s) {
        std::vector<std::vector<std::string>> result;
        std::vector<std::string> path;
        dfs(0, s, path, result);
        return result;
    }
};
