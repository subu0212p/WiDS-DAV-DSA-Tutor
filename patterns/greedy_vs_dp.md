# When greedy fails and you need dynamic programming

## What greedy means
A greedy algorithm makes the choice that looks best right now and never goes back: take the biggest coin, pick the earliest-ending meeting, take the most valuable item first. It is simple and fast. It is only correct when you can PROVE that the best local choice never spoils the best total.

## The classic failure: coin change
Coins 1, 3, 4 and target 6. Greedy takes 4, then 1, then 1: three coins. The best is 3 + 3: two coins. With coins 3 and 7 and target 9, greedy takes 7 and then cannot finish, but 3 + 3 + 3 works. "Biggest coin first" only works for special coin systems like 1, 2, 5, 10.

## How to test a greedy idea
Before coding, try to break it with tiny examples (2 or 3 items). A stress test against a brute force that tries everything does this automatically. If you cannot prove it and a small counterexample exists, the idea is wrong, not just the code.

## The dynamic programming fix
Ask: "what is the best answer for a SMALLER version of the problem?" For coins: best[v] = the fewest coins that make the value v. Then best[v] = 1 + min over coins c ≤ v of best[v - c], with best[0] = 0. Every value is solved once, using answers already known. Unreachable values stay "infinity", which also handles "impossible".

## Greedy problems that ARE correct
Activity selection (earliest end first), Dijkstra's algorithm (closest unvisited vertex first, with non-negative weights), Huffman coding, and merging intervals after sorting. Each has a proof, usually an "exchange argument": any best solution can be changed into the greedy one without getting worse.

## Common bugs
- Greedy coin change on arbitrary coins.
- Sorting by the wrong key (value instead of value per weight, start instead of end).
- Assuming that passing the samples proves the greedy idea.
