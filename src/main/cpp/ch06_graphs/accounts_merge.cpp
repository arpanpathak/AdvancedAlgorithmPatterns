#include <string>
#include <unordered_map>
#include <vector>
#include <algorithm>

class AccountsMerge {
    std::vector<int> parent, rank;

    int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    void unite(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return;
        if (rank[rx] < rank[ry]) parent[rx] = ry;
        else if (rank[rx] > rank[ry]) parent[ry] = rx;
        else { parent[ry] = rx; rank[rx]++; }
    }

public:
    /**
     * @param accounts [name, email...] lists
     * @return        merged accounts with sorted unique emails
     */
    std::vector<std::vector<std::string>> accountsMerge(
            std::vector<std::vector<std::string>>& accounts) {
        parent.resize(10001);
        rank.resize(10001, 0);

        for (int i = 0; i < 10001; i++) parent[i] = i;

        std::unordered_map<std::string, int> emailToId;
        std::unordered_map<std::string, std::string> emailToName;
        int id = 0;

        for (auto& account : accounts) {
            for (int i = 1; i < (int)account.size(); i++) {
                emailToName[account[i]] = account[0];
                if (!emailToId.count(account[i])) emailToId[account[i]] = id++;
                unite(emailToId[account[1]], emailToId[account[i]]);
            }
        }

        std::unordered_map<int, std::vector<std::string>> groups;

        for (auto& [email, _] : emailToName) {
            groups[find(emailToId[email])].push_back(email);
        }

        std::vector<std::vector<std::string>> result;

        for (auto& [_, emails] : groups) {
            std::sort(emails.begin(), emails.end());
            emails.insert(emails.begin(), emailToName[emails[0]]);
            result.push_back(emails);
        }

        return result;
    }
};
