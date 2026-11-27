#include <algorithm>
#include <cstdint>
#include <numeric>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

struct SocialOp {
    std::string type;
    std::string a;
    std::string b;
};

class OfflineSocialNetwork {
public:
    std::vector<bool> process(const std::vector<SocialOp>& ops) {
        int q = static_cast<int>(ops.size());
        if (q == 0) {
            return {};
        }

        std::unordered_map<std::string, int> idMap;
        auto getId = [&](const std::string& name) {
            auto [it, inserted] = idMap.emplace(name, static_cast<int>(idMap.size()));
            return it->second;
        };

        std::vector<std::vector<std::pair<int, int>>> tree(4 * q);
        std::vector<std::pair<int, int>> queries(q, {-1, -1});
        std::unordered_map<uint64_t, int> activeSince;

        auto packEdge = [](int u, int v) -> uint64_t {
            int lo = std::min(u, v);
            int hi = std::max(u, v);
            return (static_cast<uint64_t>(lo) << 32) | static_cast<uint32_t>(hi);
        };

        auto addInterval = [&](auto&& self, int node, int l, int r, int ql, int qr, std::pair<int, int> edge) -> void {
            if (ql > r || qr < l) {
                return;
            }
            if (ql <= l && r <= qr) {
                tree[node].push_back(edge);
                return;
            }
            int mid = l + (r - l) / 2;
            self(self, node * 2, l, mid, ql, qr, edge);
            self(self, node * 2 + 1, mid + 1, r, ql, qr, edge);
        };

        for (int t = 0; t < q; ++t) {
            int u = getId(ops[t].a);
            int v = getId(ops[t].b);
            uint64_t key = packEdge(u, v);

            if (ops[t].type == "friend") {
                activeSince.emplace(key, t);
            } else if (ops[t].type == "unfriend") {
                auto it = activeSince.find(key);
                if (it != activeSince.end()) {
                    if (it->second <= t - 1) {
                        addInterval(addInterval, 1, 0, q - 1, it->second, t - 1, {std::min(u, v), std::max(u, v)});
                    }
                    activeSince.erase(it);
                }
            } else {
                queries[t] = {u, v};
            }
        }

        for (const auto& [key, start] : activeSince) {
            int lo = static_cast<int>(key >> 32);
            int hi = static_cast<int>(key & 0xffffffffu);
            addInterval(addInterval, 1, 0, q - 1, start, q - 1, {lo, hi});
        }

        int n = static_cast<int>(idMap.size());
        std::vector<int> parent(n);
        std::vector<int> compSize(n, 1);
        std::iota(parent.begin(), parent.end(), 0);
        std::vector<std::pair<int, int>> history;
        std::vector<bool> answers;

        auto find = [&](int x) {
            while (parent[x] != x) {
                x = parent[x];
            }

            return x;
        };

        auto unite = [&](int u, int v) {
            int ru = find(u);
            int rv = find(v);
            if (ru == rv) {
                return;
            }
            if (compSize[ru] < compSize[rv]) {
                std::swap(ru, rv);
            }
            parent[rv] = ru;
            compSize[ru] += compSize[rv];
            history.emplace_back(rv, ru);
        };

        auto rollback = [&](size_t checkpoint) {
            while (history.size() > checkpoint) {
                auto [child, root] = history.back();
                history.pop_back();
                parent[child] = child;
                compSize[root] -= compSize[child];
            }
        };

        auto dfs = [&](auto&& self, int node, int l, int r) -> void {
            size_t checkpoint = history.size();

            for (auto [u, v] : tree[node]) {
                unite(u, v);
            }

            if (l == r) {
                if (queries[l].first != -1) {
                    answers.push_back(find(queries[l].first) == find(queries[l].second));
                }
            } else {
                int mid = l + (r - l) / 2;
                self(self, node * 2, l, mid);
                self(self, node * 2 + 1, mid + 1, r);
            }

            rollback(checkpoint);
        };

        dfs(dfs, 1, 0, q - 1);
        return answers;
    }
};
