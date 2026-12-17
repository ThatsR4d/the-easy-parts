#include <algorithm>
#include <iostream>
#include <utility>
#include <vector>

using namespace std;

struct Slot {
    int owner = -1;
    int price = 0;
    int dist = -1;
    int parent = -1;  // person offering the best path to this slot
};

struct Entry {
    int slot, next;
};

// Each matched person has a cheapest eligible slot at the current prices.
// All free slots have price zero. Add one person, preserving both properties.
bool repair(const vector<int>& begin, const vector<int>& edges,
            vector<Slot>& slots, vector<int>& assigned) {
    const int n = assigned.size();
    vector<int> head, touched;
    vector<Entry> entries;

    for (int root = 0; root < n; ++root) {
        if (assigned[root] != -1) continue;

        // A path to a free slot costs the net increase in moves, at most n.
        int best = n + 1, finish = -1;
        head.clear();
        entries.clear();
        touched.clear();

        // Expand the root first, then the owners of settled slots.
        int person = root, d = 0, base = 0;
        while (true) {
            for (int p = begin[person]; p < begin[person + 1]; ++p) {
                int j = edges[p];
                Slot& s = slots[j];
                int nd = base + (person != j) + s.price;
                if (nd >= best || (s.dist != -1 && s.dist <= nd)) continue;
                s.parent = person;
                if (s.owner == -1) {
                    best = nd;
                    finish = j;
                    if (best == d) break;
                    continue;
                }
                if (s.dist == -1) touched.push_back(j);
                s.dist = nd;
                // Integer Dijkstra buckets. Leave obsolete entries in place.
                if (nd >= int(head.size())) head.resize(nd + 1, -1);
                entries.push_back({j, head[nd]});
                head[nd] = int(entries.size()) - 1;
            }

            int next = -1;
            while (d < best && d < int(head.size())) {
                if (head[d] == -1) {
                    ++d;
                    continue;
                }
                Entry top = entries[head[d]];
                head[d] = top.next;
                if (slots[top.slot].dist == d) {
                    next = top.slot;
                    break;
                }
            }
            if (next == -1) break;
            person = slots[next].owner;
            // Subtract the old priced cost before adding the new one.
            base = d - (person != next) - slots[next].price;
        }
        if (finish == -1) return false;

        for (int j : touched) {
            Slot& s = slots[j];
            if (s.dist < best) s.price += best - s.dist;
            s.dist = -1;
        }
        while (finish != -1) {
            int i = slots[finish].parent;
            slots[finish].owner = i;
            swap(assigned[i], finish);
        }
    }
    return true;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, e;
    long long m;
    if (!(cin >> n >> m >> e)) return 0;

    // Keep original slot IDs intact. Compress sparse extra IDs if needed.
    const bool sparse = m > n + e;
    vector<long long> extra;
    vector<int> begin(n + 1), edges(e), assigned(n, -1);
    vector<pair<int, long long>> pairs(e);
    for (auto& [i, j] : pairs) {
        cin >> i >> j;
        ++begin[i + 1];
        if (i == j) assigned[i] = i;
        if (sparse && j >= n) extra.push_back(j);
    }
    if (sparse) {
        sort(extra.begin(), extra.end());
        extra.erase(unique(extra.begin(), extra.end()), extra.end());
    }
    for (int i = 0; i < n; ++i) begin[i + 1] += begin[i];
    vector<int> cursor = begin;
    for (auto [i, j] : pairs) {
        if (sparse && j >= n)
            j = n + (lower_bound(extra.begin(), extra.end(), j) - extra.begin());
        edges[cursor[i]++] = int(j);
    }

    vector<Slot> slots(sparse ? n + extra.size() : m);
    for (int i = 0; i < n; ++i)
        if (assigned[i] == i) slots[i].owner = i;

    if (!repair(begin, edges, slots, assigned)) {
        cout << "IMPOSSIBLE\n";
        return 0;
    }
    for (int i = 0; i < n; ++i) {
        if (i) cout << ' ';
        int j = assigned[i];
        cout << (sparse && j >= n ? extra[j - n] : j);
    }
    cout << '\n';
}
