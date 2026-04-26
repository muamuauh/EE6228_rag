# EE6228 2023-2024 Semester 2 Exam Solutions (English)

## Note
These solutions were prepared from the current local exam files, the existing `.rag_data` index, and the relevant lecture slides. The main supporting materials are:

- `exam/EE6228 2023-2024 Semester 2.pdf`
- `slides/EE6228_Lecture 4_Introduction to Max Plus Algebra.pdf`
- `slides/EE6228_Lecture 5_Introduction to Job Shop Problems.pdf`
- `slides/EE6228_Lecture 7_Introduction to Optimization Methods.pdf`
- `slides/EE6228_Lecture 8_AGV Fleet Management in MHS.pdf`
- `slides/EE6228_Course Summary_AY2025S2.pdf`

For Question 2, the one-period randomized decision problem was solved directly from the transition probabilities and terminal rewards given in the exam statement.

---

## Question 1

### Problem Restatement
Three tasks are required:

- `alpha`: uses `M1` and `M2` simultaneously for `5` hours
- `beta`: uses `M3` for `10` hours
- `gamma`: uses `M1` and `M2` simultaneously for `7` hours

The sequence may be chosen freely, but the starting times must be ordered according to the chosen sequence. The objective is to minimize the makespan.

### (i) Optimal heap / Gantt chart

Key observation:

- `alpha` and `gamma` both require `M1` and `M2`.
- Therefore they must be processed serially on those two machines.
- The total load on `M1/M2` is `5 + 7 = 12`.

Hence any feasible schedule must satisfy:

`C_max >= 12`

Now choose the sequence:

`alpha -> beta -> gamma`

Earliest feasible starting times:

- `s_alpha = 0`
- `s_beta = 0`
- `s_gamma = 5`

Completion times:

- `C_alpha = 5`
- `C_beta = 10`
- `C_gamma = 12`

Therefore:

`C_max = 12`

An equivalent optimal sequence is `beta -> alpha -> gamma`, which also gives makespan `12`.

#### Gantt Chart

```text
Time: 0    5    10   12
M1  : [ α ][   γ    ]
M2  : [ α ][   γ    ]
M3  : [    β     ]
```

### (ii) Heaps-of-pieces argument

Under the heaps-of-pieces interpretation:

- `alpha` and `gamma` both pile up on `M1` and `M2`,
- so the total height on those two resources must be at least `12`,
- while `beta` occupies only `M3` and contributes height `10` there.

Thus the heap height is lower-bounded by:

`C_max >= 12`

The sequence `alpha -> beta -> gamma` constructs a heap with:

- height `12` on `M1/M2`
- height `10` on `M3`

So the resulting overall heap height is:

`max(12, 10) = 12`

Since the lower bound is attained, the schedule is optimal.

### Final Answer

- Minimum completion time: `12`
- One optimal sequence: `alpha -> beta -> gamma`
- Another optimal sequence: `beta -> alpha -> gamma`

---

## Question 2

### Problem Restatement
State set:

`S = {s1, s2}`

Action sets:

- `A(s1) = {a11, a12}`
- `A(s2) = {a21, a22}`

Immediate rewards:

- `r(s1, a11) = 5`
- `r(s1, a12) = 10`
- `r(s2, a21) = -1`
- `r(s2, a22) = 2`

Transition probabilities:

- `p(s1|s1,a11)=0.5`, `p(s2|s1,a11)=0.5`
- `p(s1|s1,a12)=0`, `p(s2|s1,a12)=1`
- `p(s1|s2,a21)=0.8`, `p(s2|s2,a21)=0.2`
- `p(s1|s2,a22)=0.1`, `p(s2|s2,a22)=0.9`

Terminal rewards:

- `v(s1)=5`
- `v(s2)=-5`

### (i) Expected rewards and transition probabilities under the given randomized rule

The decision rule is:

- at `s1`, choose `a11` with probability `q`, and `a12` with probability `1-q`
- at `s2`, choose `a21` with certainty

#### Expected reward at `s1`

`r(s1,d(s1)) = q*5 + (1-q)*10 = 10 - 5q`

#### Expected reward at `s2`

Since `a21` is chosen with certainty:

`r(s2,d(s2)) = -1`

#### Expected transition probabilities

From `s1`:

`p(s1|s1,d(s1)) = q*0.5 + (1-q)*0 = 0.5q`

`p(s2|s1,d(s1)) = q*0.5 + (1-q)*1 = 1 - 0.5q`

From `s2`:

`p(s1|s2,d(s2)) = 0.8`

`p(s2|s2,d(s2)) = 0.2`

### (ii) Randomized policy maximizing the one-period total expected reward

Define the one-period total expected reward:

`J(s,a) = r(s,a) + sum p(s'|s,a) v(s')`

#### At `s1`

For `a11`:

`J(s1,a11) = 5 + 0.5*5 + 0.5*(-5) = 5`

For `a12`:

`J(s1,a12) = 10 + 0*5 + 1*(-5) = 5`

Hence, at `s1`, both actions are equally good, so any randomization level `q in [0,1]` is optimal.

#### At `s2`

For `a21`:

`J(s2,a21) = -1 + 0.8*5 + 0.2*(-5) = 2`

For `a22`:

`J(s2,a22) = 2 + 0.1*5 + 0.9*(-5) = -2`

Hence, the optimal choice at `s2` is `a21` with probability `1`.

### Optimal Policy

- At `s1`: any `q in [0,1]` is optimal
- At `s2`: choose `a21` with probability `1`

The optimal one-period values are:

- `V*(s1) = 5`
- `V*(s2) = 2`

---

## Question 3

### Problem Restatement

Product A:

- `A1: (M1, 10)`
- `A2: (M2, 5)`
- `A3: (M1, 5)`

Product B:

- `B1: (M2, 5)`
- `B2: (M1, 15)`

Objective: minimize the makespan.

### (i) Optimal schedule from the Gantt chart

Look first at the total workload on `M1`:

- `A1 = 10`
- `B2 = 15`
- `A3 = 5`

So:

`load(M1) = 30`

Therefore, any schedule must satisfy:

`C_max >= 30`

Now consider the following schedule:

#### Machine `M1`

- `A1: 0 - 10`
- `B2: 10 - 25`
- `A3: 25 - 30`

#### Machine `M2`

- `B1: 0 - 5`
- idle: `5 - 10`
- `A2: 10 - 15`

This schedule respects:

- `A2` after `A1`
- `A3` after `A2`
- `B2` after `B1`

and yields:

`C_max = 30`

#### Gantt Chart

```text
Time: 0    5    10   15   20   25   30
M1  : [   A1   ][      B2      ][ A3 ]
M2  : [ B1 ][ idle ][ A2 ]
```

Hence the schedule is optimal because it achieves the lower bound.

### (ii) LP formulation and feasibility verification

Let the start-time variables be:

- `s_A1, s_A2, s_A3`
- `s_B1, s_B2`
- `C_max`

Fix the machine orders according to the above schedule:

- on `M2`: `B1` before `A2`
- on `M1`: `A1` before `B2`, and `B2` before `A3`

Then the LP is:

#### Objective

`min C_max`

#### Technological precedence constraints

`s_A2 >= s_A1 + 10`

`s_A3 >= s_A2 + 5`

`s_B2 >= s_B1 + 5`

#### Machine-order constraints

`s_A2 >= s_B1 + 5`

`s_B2 >= s_A1 + 10`

`s_A3 >= s_B2 + 15`

#### Makespan definition

`C_max >= s_A3 + 5`

`C_max >= s_B2 + 15`

#### Nonnegativity

`s_A1, s_A2, s_A3, s_B1, s_B2 >= 0`

Substitute the schedule from part (i):

- `s_A1 = 0`
- `s_B1 = 0`
- `s_A2 = 10`
- `s_B2 = 10`
- `s_A3 = 25`
- `C_max = 30`

All constraints are satisfied, so the schedule is feasible.

Since `30` also matches the lower bound from the total workload on `M1`, the schedule is optimal.

### Final Answer

- Optimal makespan: `30`
- One optimal schedule:
  - `M1: A1(0,10), B2(10,25), A3(25,30)`
  - `M2: B1(0,5), A2(10,15)`

---

## Question 4

### (i) Linear programming formulation

Let:

- `x1` = number of Type 1 machines
- `x2` = number of Type 2 machines

Objective:

`max Z = 5x1 + 3x2`

Subject to:

`15000x1 + 10000x2 <= 50000`

`x1 + x2 <= 5`

`x1, x2 >= 0`

If machine counts must be integral in practice, add:

`x1, x2 in Z_+`

The budget constraint can be simplified to:

`3x1 + 2x2 <= 10`

### (ii) Graphical solution

Feasible vertices:

- `(0,0)`
- `(0,5)`
- `(10/3,0)`

Evaluate the objective:

- `Z(0,0) = 0`
- `Z(0,5) = 15`
- `Z(10/3,0) = 50/3 ≈ 16.67`

So the LP-relaxation optimum is:

- `x1* = 10/3`
- `x2* = 0`

with maximum daily production:

`Z* = 50/3 ≈ 16.67`

#### Integer interpretation

If the machine counts are required to be integers, compare the nearby feasible integer points:

- `(3,0)` gives `15`
- `(2,2)` gives `16`
- `(1,3)` gives `14`
- `(0,5)` gives `15`

Hence the best integer solution is:

- `x1 = 2`
- `x2 = 2`

with production:

`16`

### Final Answer

- LP graphical optimum: `(10/3,0)` with production `50/3`
- If integer machine counts are enforced: `(2,2)` with production `16`

---

## Question 5

### Problem Restatement

Let:

- `n1` = number of AGVs assigned to Route 1 (`P -> A -> D`)
- `n2` = number of AGVs assigned to Route 2 (`P -> B -> D`)

Given:

- Total parcels = `20`
- Each AGV carries one parcel
- Therefore: `n1 + n2 = 20`
- Route completion times:
  - `T1(n1) = 0.2 n1`
  - `T2(n2) = 0.1 n2`
- Costs:
  - `C1(n1) = n1`
  - `C2(n2) = 3n2`
- Work starts at 1pm and must finish no later than 3pm, so the total completion time cannot exceed `2` hours

### Model

Objective:

`min C = n1 + 3n2`

Subject to:

`n1 + n2 = 20`

`0.2 n1 <= 2`

`0.1 n2 <= 2`

`n1, n2 >= 0`

Simplify the time constraints:

- `n1 <= 10`
- `n2 <= 20`

The second one is automatically satisfied once `n1 + n2 = 20`, so the critical constraint is:

`n1 <= 10`

### Solve

Using `n2 = 20 - n1`, the total cost becomes:

`C = n1 + 3(20 - n1) = 60 - 2n1`

To minimize `C`, maximize `n1`.

Since `n1 <= 10`, the best choice is:

- `n1 = 10`
- `n2 = 10`

Check the completion times:

- `T1 = 0.2 * 10 = 2` hours
- `T2 = 0.1 * 10 = 1` hour

Both meet the deadline.

Total cost:

`C = 10 + 3*10 = 40`

### Final Answer

- Optimal dispatch plan: `10` AGVs on Route 1 and `10` AGVs on Route 2
- Minimum total transportation cost: `40`
- Completion times:
  - Route 1: exactly `2` hours, i.e. completes at 3pm
  - Route 2: `1` hour, i.e. completes at 2pm

---

## Summary

The key methods tested in this paper align well with the course topics:

- Q1: heaps-of-pieces / max-plus / concurrency lower bounds
- Q2: randomized decisions and one-period dynamic programming
- Q3: job-shop scheduling and LP with fixed machine orders
- Q4: linear programming and graphical solution
- Q5: AGV dispatching model and constrained cost minimization
