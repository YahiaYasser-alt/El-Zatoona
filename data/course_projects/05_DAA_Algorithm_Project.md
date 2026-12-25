# EED461 / CSE431s — Design & Analysis of Algorithms Project

## README
# Algorithm-Project

## Project Report Summary
Ain Shams University 
Faculty of Engineering 
Computer Engineering and Software Systems (CESS) Program 
 
EED461: Design and Analysis of Algorithms 
Course Project Report 
Academic Year 2026 / 2027 

EED461: Design and Analysis of Algorithms — Project Report    |    Page 2 
Task 1: Coin Removal 
Required Technique: Greedy   |   Function: removeCoins(n, coins) -> (possible, flips) 
1. Assumptions 
• The row is a single straight line of n >= 1 coins, given as 'H' (heads) or 'T' (tails). 
• The returned flips array contains 0-based indices of the removed coins in removal order. 
• If the row cannot be cleared, possible = false and flips is empty. 
• Neighbors are always the original left and right positions; removing a coin does not close the gap. 
• Several valid removal orders may exist; returning any valid order is accepted. 
2. Algorithm Explanation 
Key observation: A coin is flipped once for each neighbor removed before it, and a coin can only be removed while 
showing heads. Therefore, a coin starting as H needs an even number of earlier -removed neighbors (0 or 2), while a 
coin starting as T needs an odd number (exactly 1). 
• Step 1 — Order between neighbors: Let h[i] = 1 if coin i is H and 0 if T. Let a[i] = 1 mean coin i is removed before 
coin i+1 (and 0 for the opposite). Compute a[0] = h[0] and a[i] = a[i-1] XOR h[i]. In words, an H coin reverses the 
direction and a T coin keeps it. 
• Step 2 — Feasibility check: The last coin has no right neighbor, so we check that a[n-2] XOR h[n-1] = 1 (which 
holds if and only if the total number of heads is odd; for n = 1, the single coin must be H). If this fails, return 
possible = false. 
• Step 3 — Greedy removal: For each coin, count how many neighbors must be removed before it (waiting[]). 
Repeatedly pick any coin with waiting = 0, remove it, add its index to flips, and decrement waiting for any 
neighbor waiting on it. A ready coin always shows heads when picked, and no choice ever needs to be undone.  
Worked example for coins = H H H T T (output: possible = true, flips = [0, 2, 3, 1, 4]):  
Step Coin Removed Row After (_ = removed) 
Start — H H H T T 
1 0 _ T H T T 
2 2 _ H _ H T 
3 3 _ H _ _ H 
4 1 _ _ _ _ H 
5 4 _ _ _ _ _ 
 
3. Test Cases and Program Output 
Case Input Expected Output Notes 
1 n = 3, coins = H H H possible = true, flips = [0, 2, 1] Odd number of heads (3) 
2 n = 3, coins = T H T possible = true, flips = [1, 2, 0] Odd number of heads (1) 
3 n = 5, coins = H H H T T possible = true, flips = [0, 2, 3, 1, 4] Odd number of heads (3) 
4 n = 2, coins = H H possible = false, flips = [] Even number of heads (2) 
5 n = 6, coins = T H H T H H possible = false, flips = [] Project statement example (4 
heads) 
 

EED461: Design and Analysis of Algorithms — Project Report    |    Page 3 
 
Figure 1.1: Console output for Task 1 test cases (valid=true confirms replay verification). 
 
Figure 1.2: Task 1 test driver (Main.java). 
4. Time and Space Complexity 
• Time Complexity — O(n): Building arrays h and a takes one pass, counting waiting values takes one pass, and the 
greedy loop removes each coin once with O(1) work per coin. 
• Space Complexity — O(n): Arrays h, a, waiting, flips, and the queue of ready coins each store at most n entries. 

EED461: Design and Analysis of Algorithms — Project Report    |    Page 4 
Task 2: Domino Tiling 
Required Technique: Brute Force   |   Function: tileDominoes(n, missing1, missing2) -> (possible, dominoes) 
1. Assumptions 
• Board size is between 2 and 8 (2 <= n <= 8), using 0-based coordinates (row, col) from 0 to n - 1. 
• Both missing squares are distinct cells inside the board. Although stand
