# EE6228 2024-2025 Semester 2 Exam Solutions (English)

## Note
These solutions were prepared from the local exam file, the existing `.rag_data` index, and the corresponding lecture slides. The main supporting materials are:

- `exam/EE6228 2024-2025 Semester 2.pdf`
- `slides/EE6228_Lecture 4_Introduction to Max Plus Algebra.pdf`
- `slides/EE6228_Lecture 5_Introduction to Job Shop Problems.pdf`
- `slides/EE6228_Lecture 7_Introduction to Optimization Methods.pdf`
- `slides/EE6228_Lecture 8_AGV Fleet Management in MHS.pdf`
- `slides/EE6228_Course Summary_AY2025S2.pdf`

The corrupted operation and machine symbols in Question 1 were recovered by OCR as:

- operations: `alpha, beta, gamma, sigma`
- machines: `W1, W2, W3`

---

## Question 1

### Problem Restatement

The four operations are:

- `alpha`: uses `W1` and `W3`, duration `2`
- `beta`: uses `W2`, duration `3`
- `gamma`: uses `W1` and `W2`, duration `3`
- `sigma`: uses `W3`, duration `2`

The given order is `alpha -> beta -> gamma -> sigma`. The tasks are:

1. write the max-plus matrix of each operation
2. compute the makespan using heaps-of-pieces theory and draw the heap / Gantt chart
3. determine whether another sequence can give a smaller makespan

### (a) Max-plus matrix of each operation

Let `epsilon = -infinity`, and order the state vector as:

`x = [x_W1, x_W2, x_W3]^T`

For an operation that occupies a subset of machines with duration `d`:

- each used machine gets updated to `max(current heights on the used machines) + d`
- each unused machine keeps its previous height

Hence the operation matrices are:

#### Operation `alpha` (`W1, W3`, duration 2)

```text
A_alpha =
[ 2   epsilon   2 ]
[ epsilon  0   epsilon ]
[ 2   epsilon   2 ]
```

#### Operation `beta` (`W2`, duration 3)

```text
A_beta =
[ 0   epsilon   epsilon ]
[ epsilon   3   epsilon ]
[ epsilon   epsilon   0 ]
```

#### Operation `gamma` (`W1, W2`, duration 3)

```text
A_gamma =
[ 3   3   epsilon ]
[ 3   3   epsilon ]
[ epsilon   epsilon   0 ]
```

#### Operation `sigma` (`W3`, duration 2)

```text
A_sigma =
[ 0   epsilon   epsilon ]
[ epsilon   0   epsilon ]
[ epsilon   epsilon   2 ]
```

### (b) Makespan by heaps-of-pieces theory and Gantt chart

#### Lower bound

Consider machine `W2`:

- `beta` uses `W2` for `3`
- `gamma` uses `W2` for `3`

So the total required workload on `W2` is `6`, which gives the lower bound:

`C_max >= 6`

#### Earliest feasible schedule for the original order `alpha -> beta -> gamma -> sigma`

Take the earliest feasible starting times:

- `s_alpha = 0`
- `s_beta = 0`
- `s_gamma = max(C_alpha on W1, C_beta on W2) = max(2,3) = 3`
- `s_sigma = max(s_gamma, C_alpha on W3) = max(3,2) = 3`

Therefore the completion times are:

- `C_alpha = 2`
- `C_beta = 3`
- `C_gamma = 6`
- `C_sigma = 5`

Hence:

`C_max = max(2,3,6,5) = 6`

Since this matches the lower bound, the sequence is optimal.

#### Gantt Chart

```text
Time: 0    2    3    5    6
W1  : [ α ][   γ   ]
W2  : [   β   ][ γ ]
W3  : [ α ][ σ ]
```

### (c) Is there another sequence with a smaller makespan?

Answer: **No.**

Reason:

- `beta` and `gamma` both need `W2`
- their total workload on `W2` is `3 + 3 = 6`
- therefore no feasible schedule can have makespan below `6`

Since part (b) already achieved `C_max = 6`, the global optimum is:

`C_max^* = 6`

#### Remark

There are other **equally optimal** sequences, for example:

- `beta -> alpha -> gamma -> sigma`
- `alpha -> beta -> sigma -> gamma`

They also attain makespan `6`, but none can do better.

### Final Answer

- Makespan of the given order `alpha -> beta -> gamma -> sigma`: `6`
- No smaller makespan exists
- Optimal value: `C_max^* = 6`

---

## Question 2

### Problem Restatement

Let:

- `x_A` = number of products made in Factory A
- `x_B` = number of products made in Factory B

Given:

- Factory A capacity: `8`
- Factory B capacity: `6`
- total manufacturing cost cannot exceed `11000`
- in parts (a) and (b), the total output is fixed at `10`

Per-unit net profit:

- A: `2000 - 1000 = 1000`
- B: `2500 - 1200 = 1300`

### (a) Integer programming formulation

Objective:

`max Z = 1000 x_A + 1300 x_B`

Subject to:

`x_A + x_B = 10`

`x_A <= 8`

`x_B <= 6`

`1000 x_A + 1200 x_B <= 11000`

`x_A, x_B in Z_+`

### (b) Optimal production quantities when total output is fixed at 10

From the equality constraint:

`x_B = 10 - x_A`

Substitute into the budget constraint:

`1000 x_A + 1200(10 - x_A) <= 11000`

which gives:

`12000 - 200 x_A <= 11000`

`x_A >= 5`

Together with the capacity limits:

- `x_A <= 8`
- `x_B = 10 - x_A <= 6`, i.e. `x_A >= 4`

the feasible integer points are:

- `(5,5), (6,4), (7,3), (8,2)`

Evaluate the objective:

- `(5,5)`: `1000*5 + 1300*5 = 11500`
- `(6,4)`: `11200`
- `(7,3)`: `10900`
- `(8,2)`: `10600`

So the optimal solution is:

- `x_A = 5`
- `x_B = 5`

with maximum net profit:

`Z_max = 11500`

### (c) If the total number of products is not fixed

The model becomes:

`max Z = 1000 x_A + 1300 x_B`

subject to

`x_A <= 8`

`x_B <= 6`

`1000 x_A + 1200 x_B <= 11000`

`x_A, x_B >= 0`

#### LP graphical solution

The key corner points are:

- `(0,0)`
- `(8,0)`
- `(8,2.5)`
- `(3.8,6)`
- `(0,6)`

Evaluate the objective:

- `(8,0)`: `8000`
- `(8,2.5)`: `11250`
- `(3.8,6)`: `11600`
- `(0,6)`: `7800`

So the LP-relaxation optimum is:

- `x_A = 3.8`
- `x_B = 6`

with maximum daily profit:

`Z = 11600`

#### If integrality is enforced

Because products are count variables, the best nearby integer point is:

- `(3,6)` with profit `10800`

### Final Answer

- (a) integer program as above
- (b) with total output fixed at `10`, the optimal plan is `(5,5)` with profit `11500`
- (c) graphical LP optimum is `(3.8,6)` with profit `11600`
- if integer production counts are enforced, the best integer solution is `(3,6)` with profit `10800`

---

## Question 3

### Problem Restatement

Let:

- `x` = number of Type A dishes
- `y` = number of Type B dishes

Per-unit net profit:

- Type A: `20 - 10 = 10`
- Type B: `25 - 12 = 13`

Constraints:

- `x <= 8`
- `y <= 6`
- `10x + 12y <= 110`
- `x, y in Z_+`

Objective:

`max Z = 10x + 13y`

### Root node: LP relaxation

First ignore integrality:

`max Z = 10x + 13y`

subject to

- `x <= 8`
- `y <= 6`
- `10x + 12y <= 110`
- `x, y >= 0`

Because Type B gives a higher profit per unit budget, the LP optimum occurs at:

- `y = 6`
- `10x + 12*6 = 110`

So:

`x = 3.8`

and

`Z = 10*3.8 + 13*6 = 116`

This is fractional, so we branch.

### First branching on `x = 3.8`

#### Node 1: `x <= 3`

Best LP solution:

- `x = 3`
- `y = 6`

Objective:

`Z = 108`

This is integer feasible, so it becomes the incumbent:

`Z_inc = 108`

#### Node 2: `x >= 4`

To maximize profit, keep `y` as large as possible. Under the budget:

`10*4 + 12y <= 110`

`y <= 35/6 = 5.833...`

So the LP optimum is:

- `x = 4`
- `y = 35/6`

with

`Z = 40 + 13*(35/6) = 115.833...`

Still fractional, so branch again.

### Second branching on `y = 35/6`

#### Node 2a: `x >= 4, y <= 5`

Take `y = 5`. Then the budget gives:

`10x + 12*5 <= 110`

`10x <= 50`

`x <= 5`

Hence the best point is:

- `x = 5`
- `y = 5`

and

`Z = 115`

This is integer feasible, so update the incumbent:

`Z_inc = 115`

#### Node 2b: `x >= 4, y >= 6`

Since `y <= 6`, this implies `y = 6`.

Then the budget requires:

`10x + 12*6 <= 110`

`10x <= 38`

`x <= 3.8`

which contradicts `x >= 4`.

So Node 2b is infeasible and can be pruned.

### Branch-and-bound conclusion

All nodes:

- Node 1: integer feasible, value `108`
- Node 2a: integer feasible, value `115`
- Node 2b: infeasible

Therefore the global optimum is:

- `x = 5`
- `y = 5`

with maximum net profit:

`Z^* = 115`

### Final Answer

- Type A dishes: `5`
- Type B dishes: `5`
- Maximum net profit: `115`

---

## Question 4

### Problem Restatement

Bus `B1`:

- depot `A -> S1`: `10`
- loading at `S1`: `5`
- `S1 -> S2`: `10`

Bus `B2`:

- depot `F -> S1`: `8`
- loading at `S1`: `5`
- `S1 -> S2`: `8`

The driver cost is:

`c(T) = T^2`

where `T` is the total duration from leaving the depot to arriving at `S2`.

Station `S1` can serve only one bus at a time.

The first released bus departs at time `0`.

### (a) Quadratic programming formulation

Strictly speaking, if the loading order at `S1` is also optimized, this is a mixed-integer quadratic program. A clean formulation is to consider the two possible service orders separately and solve one QP per case.

---

### Case 1: `B1` loads first

Let:

- `d1, d2` = depot departure times
- `l1, l2` = loading start times at `S1`

Then:

`min J = (l1 + 15 - d1)^2 + (l2 + 13 - d2)^2`

subject to

- `d1 = 0`
- `l1 >= d1 + 10`
- `l2 >= d2 + 8`
- `l2 >= l1 + 5`
- `d2 >= 0`

Here:

- `l1 + 15` is the arrival time of `B1` at `S2`
- `l2 + 13` is the arrival time of `B2` at `S2`

---

### Case 2: `B2` loads first

`min J = (l1 + 15 - d1)^2 + (l2 + 13 - d2)^2`

subject to

- `d2 = 0`
- `l2 >= d2 + 8`
- `l1 >= d1 + 10`
- `l1 >= l2 + 5`
- `d1 >= 0`

### (b) Solve the quadratic problem

Since the cost increases with total trip duration, the optimal policy is to make the second bus depart **just in time**, so that it reaches `S1` exactly when the loading bay becomes available.

#### Case 1: B1 first

Take:

- `d1 = 0`
- earliest arrival of `B1` at `S1` is `10`
- set `l1 = 10` to avoid waiting

Then for `B1`:

- loading interval: `10 - 15`
- arrival at `S2`: `25`
- total duration: `25`
- cost: `25^2 = 625`

Now `B2` must start loading no earlier than `15`.
To avoid waiting at `S1`, require:

`d2 + 8 = 15`

so:

`d2 = 7`

Then for `B2`:

- arrival at `S1`: `15`
- loading interval: `15 - 20`
- arrival at `S2`: `28`
- total duration: `28 - 7 = 21`
- cost: `21^2 = 441`

Total cost:

`625 + 441 = 1066`

#### Case 2: B2 first

Take:

- `d2 = 0`
- `l2 = 8`

Then for `B2`:

- loading interval: `8 - 13`
- arrival at `S2`: `21`
- total duration: `21`
- cost: `441`

Now make `B1` arrive at `S1` exactly at `13`:

`d1 + 10 = 13`

so:

`d1 = 3`

Then for `B1`:

- loading interval: `13 - 18`
- arrival at `S2`: `28`
- total duration: `28 - 3 = 25`
- cost: `625`

Total cost is again:

`441 + 625 = 1066`

### Conclusion

Both service orders lead to the same optimal value:

`J^* = 1066`

#### Optimal Schedule 1

- `B1` leaves depot at `0`
- `B1` starts loading at `S1` at `10`
- `B1` leaves `S1` at `15`

- `B2` leaves depot at `7`
- `B2` starts loading at `S1` at `15`
- `B2` leaves `S1` at `20`

#### Optimal Schedule 2

- `B2` leaves depot at `0`
- `B2` starts loading at `S1` at `8`
- `B2` leaves `S1` at `13`

- `B1` leaves depot at `3`
- `B1` starts loading at `S1` at `13`
- `B1` leaves `S1` at `18`

### Final Answer

- Optimal total cost: `1066`
- There are two symmetric optimal schedules, both listed above

---

## Summary

This paper aligns closely with the main methods covered in the course:

- Q1: max-plus algebra and heaps-of-pieces
- Q2: LP / IP modeling and graphical solution
- Q3: branch-and-bound
- Q4: quadratic programming reasoning
