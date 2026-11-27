# 6.15 Accounts Merge

> **Source:** [`src/main/kotlin/disjointset/AccountMerge.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/disjointset/AccountMerge.kt)
> **Pattern:** Union-Find over emails · **Core page**

## The Problem

Given a list `accounts` where each entry has the form `[name, email1, email2, ...]`, merge any two accounts that share at least one common email address. Two accounts that share an email are guaranteed to belong to the same person and carry the same `name`; however, two accounts with the same `name` and no shared email (directly or transitively) belong to different people and must remain separate.

Return the merged accounts in any order, where each merged account has the format `[name, email1, email2, ...]` with its unique email addresses sorted in lexicographical (ASCII) order.

- Constraints: $1 \le \text{accounts.length} \le 1000$; $2 \le \text{accounts}[i].\text{length} \le 10$; $1 \le \text{accounts}[i][j].\text{length} \le 30$; `accounts[i][0]` consists of English letters and each `accounts[i][j]` ($j \ge 1$) is a valid email address.

## Examples

```
Input:  accounts = [["John","johnsmith@mail.com","john_newyork@mail.com"],
                    ["John","johnsmith@mail.com","john00@mail.com"],
                    ["Mary","mary@mail.com"],
                    ["John","johnnybravo@mail.com"]]
Output: [["John","john00@mail.com","john_newyork@mail.com","johnsmith@mail.com"],
         ["Mary","mary@mail.com"],
         ["John","johnnybravo@mail.com"]]
Explanation: Accounts 0 and 1 share "johnsmith@mail.com", so their emails merge into
             {"john00@mail.com", "john_newyork@mail.com", "johnsmith@mail.com"} under
             "John" in lexicographical order. Account 2 ("Mary") and Account 3 (a
             distinct "John" with "johnnybravo@mail.com") share no emails with any
             other account and remain separate.

Input:  accounts = [["Alex","a@mail.com","b@mail.com"],
                    ["Alex","b@mail.com","c@mail.com"],
                    ["Alex","c@mail.com","d@mail.com"]]
Output: [["Alex","a@mail.com","b@mail.com","c@mail.com","d@mail.com"]]
Explanation: Account 0 links a@mail.com and b@mail.com, Account 1 links b@mail.com
             and c@mail.com, and Account 2 links c@mail.com and d@mail.com. By
             transitivity, all four addresses form one connected component owned by
             "Alex" and are returned in sorted order.
```

<figure>
<img src="../figures/ch06_accounts_merge.svg" alt="Accounts Merge diagram"/>
</figure>

## Intuition: Emails as Vertices in a Disjoint-Set Forest

Consider the four accounts in the example above. The first two `"John"` accounts share `johnsmith@mail.com`, which acts as a bridge linking `john_newyork@mail.com` and `john00@mail.com` into a single merged account. Meanwhile, the fourth account is also named `"John"` (`johnnybravo@mail.com`), yet it shares no address with the first two and remains a separate person. Merging therefore depends on connectivity between email addresses rather than matching owner names.

A direct baseline compares every pair of accounts for a shared email and merges overlapping lists repeatedly until no further merges occur. For $A$ accounts each containing at most $L$ emails, transitive chains that link account $A_1$ to $A_2$ and $A_2$ to $A_3$ through distinct addresses force repeated pairwise scanning that takes $O(A^2 \cdot L)$ time in the worst case; each outer pass rescans account lists to catch newly bridged groups and complicates deduplication. Building an explicit undirected email-to-email adjacency graph reduces time complexity to linear in the number of email occurrences, at the cost of allocating adjacency lists and managing explicit traversal state.

Sharing an email defines an equivalence relation (reflexive, symmetric, and transitive) over the set of all email addresses. Modeling each unique email as a vertex in a Union-Find (disjoint-set union) forest and unioning every email within an account with that account's first email maintains a structural invariant: after all accounts are processed, two emails share the same representative root if and only if they belong to the same merged account.

<div class="callout keyidea">
<span class="label">Key idea</span>

Linking every email in an account to `account[1]` forms a star over that account's addresses. Let $E$ denote the total number of email occurrences across all accounts and $\alpha(E)$ denote the inverse Ackermann function (at most $4$ for all practical inputs). Whenever two accounts share an email, their stars intersect and Union-Find merges the entire equivalence class in $O(\alpha(E))$ amortized time by redirecting one root pointer in `parent` and flattening lookup paths, while `emailToName` retains the owner name for each email without grouping by potentially duplicated names.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Distinct individuals can share the same owner name (such as the two `"John"` accounts in the example). Grouping accounts by `name` instead of by email address erroneously merges unrelated people. In addition, every email must be registered in the disjoint-set forest before calling `union`, including single-email accounts that have no second address to link.

</div>

```
emailToName = {}          # email -> owner name (first seen)
uf = UnionFind()

for (name, *emails) in accounts:
    for email in emails:
        emailToName[email] = name
        uf.union(emails[0], email)     # link all of this account's emails

groups = {}               # root -> sorted emails
for email in emailToName:
    groups[uf.find(email)].append(email)

return [[emailToName[root], *sorted(emails)] for root, emails in groups]
```

Tracing the 4-account example shows how disjoint sets evolve as each account links its emails to its first address:

| Step | Account Processed | Union Operations | Disjoint Sets (Representative in Bold) |
| :--- | :--- | :--- | :--- |
| 1 | `["John", "johnsmith", "john_newyork"]` | `union(johnsmith, john_newyork)` | `{`**`johnsmith`**`, john_newyork}` |
| 2 | `["John", "johnsmith", "john00"]` | `union(johnsmith, john00)` | `{`**`johnsmith`**`, john_newyork, john00}` |
| 3 | `["Mary", "mary"]` | `union(mary, mary)` | `{`**`johnsmith`**`, john_newyork, john00}`, `{`**`mary`**`}` |
| 4 | `["John", "johnnybravo"]` | `union(johnnybravo, johnnybravo)` | `{`**`johnsmith`**`, john_newyork, john00}`, `{`**`mary`**`}`, `{`**`johnnybravo`**`}` |

**Why union with the first email of each account?** The first email acts as a local representative for that account. Linking every email in the account to this representative ensures that any two accounts sharing an email merge into the same connected component, reusing the Union-Find structure from [6.6](min-cost-to-connect-all-points.md) with email addresses as vertices.

**Why record the owner name on first encounter?** The problem guarantees that all merged accounts share the same owner name. Storing the mapping from each email to its owner name avoids grouping by name directly; once emails are partitioned by `find(email)`, the name associated with any email in a component identifies the owner of the entire merged account.

## Approach 1: Graph Traversal over an Email Adjacency List

Constructing an explicit undirected graph of email-to-email edges and running BFS or DFS to extract connected components produces the correct result, but it requires additional adjacency-list memory and traversal bookkeeping compared to Union-Find.

## Approach 2: Union-Find over Emails (Optimal)

```kotlin
class AccountMerge {
    class UnionFind<T> {
        data class Node<T>(var parent: T, var rank: Int)

        private val nodes = mutableMapOf<T, Node<T>>()

        fun add(x: T) {
            nodes.putIfAbsent(x, Node(x, 0))
        }

        fun find(x: T): T {
            val node = nodes[x] ?: throw IllegalAccessException("Value $x not found")
            if (node.parent != x) {
                node.parent = find(node.parent)          // path compression
            }
            return node.parent
        }

        fun union(x: T, y: T) {
            val rootX = find(x)
            val rootY = find(y)
            if (rootX != rootY) {
                val nodeX = nodes[rootX]!!
                val nodeY = nodes[rootY]!!
                when {
                    nodeX.rank > nodeY.rank -> nodeY.parent = rootX   // union by rank
                    nodeX.rank < nodeY.rank -> nodeX.parent = rootY
                    else -> {
                        nodeY.parent = rootX
                        nodeX.rank++
                    }
                }
            }
        }
    }

    /**
     * @param accounts [name, email...] lists
     * @return        merged accounts with sorted unique emails
     */
    fun accountsMerge(accounts: List<List<String>>): List<List<String>> {
        val emailToName = mutableMapOf<String, String>()
        val uf = UnionFind<String>()

        accounts.forEach { account ->
            val name = account[0]
            val firstEmail = account[1]

            account.drop(1).forEach { email ->
                emailToName[email] = name
                uf.add(firstEmail)
                uf.add(email)
                uf.union(firstEmail, email)      // link this account's emails
            }
        }

        val groups = mutableMapOf<String, MutableList<String>>()
        emailToName.keys.forEach { email ->
            groups.getOrPut(uf.find(email)) { mutableListOf() }.add(email)
        }

        return groups.values.map { emails ->
            listOf(emailToName[emails[0]]!!) + emails.sorted()
        }
    }
}
```

```java
import java.util.*;

public class AccountsMerge {
    private int[] parent, rank;

    private int find(int x) {
        if (parent[x] != x) parent[x] = find(parent[x]);   // path compression
        return parent[x];
    }

    private void union(int x, int y) {
        int rx = find(x), ry = find(y);
        if (rx == ry) return;
        if (rank[rx] < rank[ry]) parent[rx] = ry;          // union by rank
        else if (rank[rx] > rank[ry]) parent[ry] = rx;
        else { parent[ry] = rx; rank[rx]++; }
    }

    /**
     * @param accounts [name, email...] lists
     * @return        merged accounts with sorted unique emails
     */
    public List<List<String>> accountsMerge(List<List<String>> accounts) {
        Map<String, Integer> emailToId = new HashMap<>();
        Map<String, String> emailToName = new HashMap<>();
        parent = new int[10001];
        rank = new int[10001];

        for (int i = 0; i < 10001; i++) parent[i] = i;

        int id = 0;

        for (List<String> account : accounts) {
            String name = account.get(0);
            String first = account.get(1);

            for (int i = 1; i < account.size(); i++) {
                String email = account.get(i);
                emailToName.put(email, name);
                if (!emailToId.containsKey(email)) emailToId.put(email, id++);
                union(emailToId.get(first), emailToId.get(email));
            }
        }

        Map<Integer, List<String>> groups = new HashMap<>();

        for (String email : emailToName.keySet()) {
            int root = find(emailToId.get(email));
            groups.computeIfAbsent(root, k -> new ArrayList<>()).add(email);
        }

        List<List<String>> result = new ArrayList<>();

        for (List<String> emails : groups.values()) {
            Collections.sort(emails);
            List<String> merged = new ArrayList<>();
            merged.add(emailToName.get(emails.get(0)));
            merged.addAll(emails);
            result.add(merged);
        }

        return result;
    }
}
```

```cpp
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
```

```python
class UnionFind:
    def __init__(self):
        self.parent = {}
        self.rank = {}

    def add(self, x):
        if x not in self.parent:
            self.parent[x] = x
            self.rank[x] = 0

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])   # path compression

        return self.parent[x]

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
        elif self.rank[rx] > self.rank[ry]:
            self.parent[ry] = rx
        else:
            self.parent[ry] = rx
            self.rank[rx] += 1

def accounts_merge(accounts: list[list[str]]) -> list[list[str]]:
    """
    @param accounts: [name, email...] lists
    @return:        merged accounts with sorted unique emails
    """
    uf = UnionFind()
    email_to_name = {}

    for name, *emails in accounts:
        for email in emails:
            email_to_name[email] = name
            uf.add(email)
            uf.union(emails[0], email)      # link this account's emails

    groups = {}

    for email in email_to_name:
        groups.setdefault(uf.find(email), []).append(email)

    return [[email_to_name[emails[0]], *sorted(emails)] for emails in groups.values()]
```

```rust
use std::collections::HashMap;

struct UnionFind {
    parent: HashMap<String, String>,
    rank: HashMap<String, usize>,
}

impl UnionFind {
    fn new() -> Self { Self { parent: HashMap::new(), rank: HashMap::new() } }

    fn add(&mut self, x: String) {
        self.parent.entry(x.clone()).or_insert_with(|| x.clone());
        self.rank.entry(x).or_insert(0);
    }

    fn find(&mut self, x: String) -> String {
        let p = self.parent.get(&x).unwrap().clone();
        if p != x {
            let root = self.find(p);
            self.parent.insert(x, root.clone());
            root
        } else {
            x
        }
    }

    fn union(&mut self, x: String, y: String) {
        let rx = self.find(x);
        let ry = self.find(y);
        if rx == ry { return; }
        let (rrx, rry) = (self.rank[&rx], self.rank[&ry]);
        if rrx < rry { self.parent.insert(rx, ry); }
        else if rrx > rry { self.parent.insert(ry, rx); }
        else { self.parent.insert(ry, rx.clone()); self.rank.insert(rx, rrx + 1); }
    }
}

impl Solution {
    /// @param accounts [name, email...] lists
    /// @return        merged accounts with sorted unique emails
    pub fn accounts_merge(accounts: Vec<Vec<String>>) -> Vec<Vec<String>> {
        let mut uf = UnionFind::new();
        let mut email_to_name: HashMap<String, String> = HashMap::new();

        for account in &accounts {
            let name = account[0].clone();

            for email in account.iter().skip(1) {
                email_to_name.insert(email.clone(), name.clone());
                uf.add(email.clone());
                uf.union(account[1].clone(), email.clone());
            }
        }

        let mut groups: HashMap<String, Vec<String>> = HashMap::new();

        for email in email_to_name.keys() {
            groups.entry(uf.find(email.clone())).or_default().push(email.clone());
        }

        let mut result = Vec::new();

        for mut emails in groups.into_values() {
            emails.sort();
            let name = email_to_name[&emails[0]].clone();
            let mut merged = vec![name];
            merged.append(&mut emails);
            result.push(merged);
        }

        result
    }
}
```

## Dry Run

**Input:** `accounts = [["John","johnsmith@mail.com","john_newyork@mail.com"], ["John","johnsmith@mail.com","john00@mail.com"], ["Mary","mary@mail.com"], ["John","johnnybravo@mail.com"]]`

```
Phase 1: Register emails and union each account's emails to its first email
  acc0 ("John"): add johnsmith@mail.com, john_newyork@mail.com
                 union(johnsmith@mail.com, john_newyork@mail.com)  -> root: johnsmith@mail.com (rank 1)
  acc1 ("John"): add john00@mail.com
                 union(johnsmith@mail.com, john00@mail.com)        -> root: johnsmith@mail.com (rank 1)
  acc2 ("Mary"): add mary@mail.com
                 union(mary@mail.com, mary@mail.com)               -> root: mary@mail.com (rank 0)
  acc3 ("John"): add johnnybravo@mail.com
                 union(johnnybravo@mail.com, johnnybravo@mail.com) -> root: johnnybravo@mail.com (rank 0)

Phase 2: Group unique emails by find(email)
  johnsmith@mail.com   -> [johnsmith@mail.com, john_newyork@mail.com, john00@mail.com]
  mary@mail.com        -> [mary@mail.com]
  johnnybravo@mail.com -> [johnnybravo@mail.com]

Phase 3: Sort each group and prepend emailToName[emails[0]]
  Output: [["John","john00@mail.com","john_newyork@mail.com","johnsmith@mail.com"],
           ["Mary","mary@mail.com"],
           ["John","johnnybravo@mail.com"]]
```

The union through the shared email performs the merge: `acc0` and `acc1` converge because both connect to `johnsmith@mail.com`, and the transitive closure of Union-Find automatically groups all accounts linked by shared emails. Union by rank and path compression keep each disjoint-set operation near $O(1)$ amortized time.

## Complexity

**Time.** Let $E$ be the total number of email occurrences across all accounts, and let $\alpha(E)$ be the inverse Ackermann function arising from union by rank with path compression. Union-Find operations take near-linear time (excluding the $O(E \log E)$ sorting of unique emails within components):

$$
T(E, \alpha) = O(E \cdot \alpha(E))
$$

In the algorithm, each email occurrence triggers one `add` registration, one `union` pointer update to its account's first email, and one `find` lookup to place the email into its root's bucket in `groups`.

**Space.** Storing the disjoint-set forest, owner lookup table, and grouped output buckets requires linear space in the number of emails $E$:

$$
S(E) = O(E)
$$

In memory, each unique email occupies one entry in `parent`, `rank`, `emailToName`, and one slot inside `groups`.

## Variants and Follow-Ups

- **Redundant Connection** ([6.11](redundant-connection.md)): uses the same Union-Find structure to identify the first edge that closes a cycle.
- **The Earliest Moment Everyone Became Friends** ([6.10](the-earliest-moment-everyone-became-friends.md)): processes time-ordered unions until all vertices belong to a single component.
- **Design question:** *Why model emails as vertices rather than accounts?* The equivalence relation is defined over shared email addresses, so emails are the natural endpoints of the unions within each account. Modeling accounts as vertices would require an auxiliary email-to-account index and a second pass to deduplicate and collect emails, illustrating the vertex-selection principle discussed in [6.6](min-cost-to-connect-all-points.md).
