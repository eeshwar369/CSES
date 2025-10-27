
'''
# Intuition (quick recap)

We want the *shortest* string over `{A,C,G,T}` that **is not** a subsequence of the given string `S` (length up to (10^6)).
Key observations:

* If some letter (e.g. `A`) does not appear in `S` at all, the answer is that single letter. So answer length could be 1.
* If every single letter appears, maybe some 2-letter string (like `AA`) is missing as a subsequence, etc.
* We can treat the problem as: from each position `i` in `S` (meaning "we are looking for subsequences starting at or after index `i`"), what is the shortest string that is *not* a subsequence of `S[i:]`? Call that `f(i)`. We want `f(0)` and one example string that achieves it.

We will:

1. Precompute `next[i][c]`: for each index `i` (0..n) and each letter `c` in the alphabet, `next[i][c]` is the smallest index `j >= i` such that `S[j] == c`, or `n` meaning "no occurrence" (we use `n` as sentinel).
2. Compute `f(i)` for all `i` using a simple recurrence (dynamic programming).
3. Reconstruct one shortest missing string using `next` and `f`.

This runs in (O(n \cdot |\Sigma|)) time and (O(n \cdot |\Sigma|)) memory (|\Sigma| = 4 here).

---

# Step 1 — Build `next` array

Define alphabet mapping: `A -> 0, C -> 1, G -> 2, T -> 3`.

We make a 2D array `next` of size `(n+1) x 4`. Semantics:

* `next[i][x]` = smallest index `j >= i` with `S[j] == letter(x)`, or `n` if none.

Construction (backwards):

* Initialize `next[n][*] = n` (past-the-end — no letters).
* For `i` from `n-1` down to `0`:

  * copy `next[i] = next[i+1]`
  * set `next[i][index(S[i])] = i`

Example small run (conceptual):

* S = `ACGTACGT`, n = 8.
* `next[0]['A'] = 0`, `next[0]['C'] = 1`, etc.

Why this helps: given a candidate string `T`, we can test whether `T` is a subsequence by starting at `pos = 0` and for each char `c` moving `pos = next[pos][c] + 1`. If at any step `next[pos][c] == n`, `T` is not a subsequence.

---

# Step 2 — DP for shortest missing length `f(i)`

Define `f(i)` = length of the shortest string (over alphabet) that is **not** a subsequence of `S[i:]`.

Base reasoning:

* If for some character `c`, `next[i][c] == n` (no occurrence of `c` at or after `i`), then the string consisting of that single `c` is not a subsequence of `S[i:]`, so `f(i) = 1`.
* Otherwise, every single-letter string is a subsequence of `S[i:]`, so the shortest missing string must have length ≥ 2. If we choose the first character `c`, then the remainder of the string must be a string that is not a subsequence of `S[next[i][c] + 1:]`. So:
  [
  f(i) = 1 + \min_{c \in \Sigma} f(next[i][c] + 1)
  ]
  This gives a simple recurrence. We compute `f` for `i` from `n` down to `0`:
* `f[n] = 1` (from position after the end, no characters exist so any single letter is missing).
* For `i = n-1` down to `0`, check if any `next[i][c] == n` — if yes `f[i] = 1` else `f[i] = 1 + min_c f[next[i][c] + 1]`.

Proof of correctness sketch (induction):

* `f(i)` as defined gives minimal length: if a single letter is missing, length 1 is minimal. Otherwise, any missing string must begin with some letter `c` — the shortest missing starting with `c` has length `1 + f(next[i][c] + 1)`. Minimizing over `c` yields the optimal choice.

---

# Step 3 — Reconstruct the string

Given `f(0)`, we reconstruct one missing string `T`:

Start `i = 0`. Repeat until you have appended `f(0)` characters:

1. If some `c` has `next[i][c] == n`, append that `c` and stop (we've found a missing single-letter at this stage).
2. Otherwise find `c` minimizing `f(next[i][c] + 1)`. Append `c`. Set `i = next[i][c] + 1` and continue.
   Stop when you have produced `f(0)` characters (the recurrence ensures this will happen).

This greedily uses the `c` that leads to the smallest remaining required length, so it produces a valid shortest missing string.

---

# Complexity & Memory

* Time to build `next`: (O(4n)) — we process each position and 4 letters.
* Time to compute `f`: (O(4n)).
* Reconstruction: at most `f(0)` steps, each O(4) check → negligible compared to (n).
  Total: (O(n)) (with constant factor 4).
  Memory: `next` is size `(n+1) * 4` integers (~ 4n), `f` is `n+1` integers.

For `n = 10^6`, this is fine in Python if you use arrays of ints (about a few dozen MB).

---

# Example (tiny walkthrough)

S = `ACGTACGT` (n = 8).

* All letters `A/C/G/T` appear → no single-letter answer → `f(0) > 1`.
* We compute `f` backwards; you’ll find `f(0) = 3`. One possible shortest missing string is `AAA`:

  * `A` exists → jump to next `A` and continue; but after using all `A`s you'll run out before you get `AAA` as subsequence.
  * The DP ensures length 3 is minimal and reconstructing picks `A` repeatedly (or another sequence of length 3) that can't be a subsequence.

You can test the program with other small inputs like `AAAA`:

* `C` is missing → answer `C` (length 1).


'''

# Implementation (Python, efficient)

import sys

def shortest_missing_subsequence(S):
    n = len(S)
    # map letters to indices
    idx = {'A':0, 'C':1, 'G':2, 'T':3}
    alph = ['A','C','G','T']

    # next_pos: (n+1) x 4, use n as sentinel meaning "no occurrence"
    next_pos = [[n]*4 for _ in range(n+1)]
    for i in range(n-1, -1, -1):
        # copy from i+1
        row = next_pos[i+1]
        next_pos[i][0] = row[0]
        next_pos[i][1] = row[1]
        next_pos[i][2] = row[2]
        next_pos[i][3] = row[3]
        # update S[i]
        next_pos[i][idx[S[i]]] = i

    # f[i]: shortest missing length starting at i
    f = [0] * (n+1)
    f[n] = 1  # from past-the-end, any single letter missing
    for i in range(n-1, -1, -1):
        # if any letter missing at or after i, f[i] = 1
        missing = False
        best = 10**9
        for c in range(4):
            nx = next_pos[i][c]
            if nx == n:
                missing = True
                break
            else:
                # candidate length = 1 + f[nx + 1]
                val = 1 + f[nx + 1]
                if val < best:
                    best = val
        f[i] = 1 if missing else best

    # reconstruct one string of length f[0]
    res = []
    i = 0
    need = f[0]
    while need > 0:
        # if some letter missing at or after i, just append it and break
        found_missing = False
        for c in range(4):
            if next_pos[i][c] == n:
                res.append(alph[c])
                found_missing = True
                need -= 1
                break
        if found_missing:
            break

        # otherwise choose c that minimizes f[next[i][c] + 1]
        best_c = 0
        best_val = 10**9
        for c in range(4):
            val = f[next_pos[i][c] + 1]
            if val < best_val:
                best_val = val
                best_c = c

        res.append(alph[best_c])
        i = next_pos[i][best_c] + 1
        need -= 1

    return ''.join(res)

if __name__ == "__main__":
    S = sys.stdin.readline().strip()
    print(shortest_missing_subsequence(S))
