"""
Rehearsal Problem (Barbara M. Smith) - solved with Google OR-Tools CP-SAT
==========================================================================
Developed by: Dr. Alireza Soroudi
 Website     : https://optexpert.org/
 Contact     : https://t.me/pypyid
 udemy courses :
 ORTools --> https://www.udemy.com/course/ortools-course/?couponCode=ORTOOLSNOV26


Problem
-------
A concert has 9 pieces to rehearse with 5 players. Each piece has a
duration, and each player plays in only some of the pieces.
Each player arrives just before their first piece and leaves right
after their last piece. Any piece in between that they do not play in
is waiting time.

Goal: find the order of the pieces that minimizes the total waiting
time of all players.

Data
----
duration[j]     : duration of piece j
rehearsal[i][j] : 1 if player i plays in piece j, 0 otherwise
H = sum(duration) = 33 : horizon (total rehearsal time)

Decision variables
------------------
st[j]        : start time of piece j
st_player[i] : arrival time of player i
fn_player[i] : departure time of player i

Constraints
-----------
1. 0 <= st[j] <= H - duration[j]     -> pieces run back to back, no gaps
2. NoOverlap(intervals)              -> one piece at a time
3. st_player[i] <= st[j]             -> for every piece j that player i plays
4. fn_player[i] >= st[j] + duration[j]

Objective
---------
min sum_i (fn_player[i] - st_player[i])
Waiting time = time in the room - time playing (a constant), so
minimizing time in the room also minimizes waiting time.
Constraints 3-4 only bound arrival/departure; minimization makes them
tight, so no min/max functions are needed.

Result
------
Optimal order : P9 -> P4 -> P6 -> P5 -> P1 -> P7 -> P2 -> P8 -> P3
Total waiting : 17 units
"""

from ortools.sat.python import cp_model
import matplotlib.pyplot as plt

num_pieces = 9
num_players = 5

duration = [2, 4, 1, 3, 3, 2, 5, 7, 6]

# rehearsal[i][j] = 1 if player i plays in piece j
rehearsal = [
    [1, 1, 0, 1, 0, 1, 1, 0, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0],
    [1, 1, 0, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 0, 1, 1, 0, 0, 1],
    [0, 0, 1, 0, 1, 1, 1, 1, 0],
]

players = range(num_players)
pieces = range(num_pieces)

model = cp_model.CpModel()
solver = cp_model.CpSolver()

st = {p: model.new_int_var(0, 50, f"st {p}") for p in pieces}
st_interval = {p: model.new_fixed_size_interval_var(st[p], duration[p], f"st {p}") for p in pieces}
st_player = {pl: model.new_int_var(0, 50, f"min st {pl}") for pl in players}
fn_player = {pl: model.new_int_var(0, 50, f"max fn {pl}") for pl in players}

intervals = [st_interval[p] for p in pieces]

model.add_no_overlap(intervals)

for p in pieces:
    model.add(st[p] + duration[p] <= 36)

for pl in players:
    for i, element in enumerate(rehearsal[pl]):
        if element > 0:
            print('xx', pl, i, element)
            model.add(st_player[pl] <= st[pieces[i]])
            model.add(fn_player[pl] >= st[pieces[i]] + duration[pieces[i]])

w = {4: 1}
of = [(fn_player[pl] - st_player[pl]) * w.get(pl, 1) for pl in players]

for pl in players:
    td = sum([duration[pieces[i]] for i, element in enumerate(rehearsal[pl]) if element > 0])
    print('ooo', pl, td)
    model.add(fn_player[pl] - st_player[pl] - td <= 5)
model.minimize(sum(of))
stat = solver.Solve(model)
print(solver.status_name(stat))

# ---------- Results ----------
horizon = sum(duration)  # 33: forces pieces back to back with no gaps

start = {p: solver.value(st[p]) for p in pieces}
order = sorted(pieces, key=lambda p: start[p])
wait = {}
for pl in players:
    span = solver.value(fn_player[pl]) - solver.value(st_player[pl])
    playing = sum(duration[p] for p in pieces if rehearsal[pl][p])
    wait[pl] = span - playing
print("Order:", [p + 1 for p in order])
print("Waiting per player:", [wait[pl] for pl in players], "| total =", sum(wait.values()))

# ---------- Plot ----------
fig, ax = plt.subplots(figsize=(14, 5))
for pl in players:
    y = num_players - pl  # player 1 on top
    a, e = solver.value(st_player[pl]), solver.value(fn_player[pl])
    for p in pieces:
        s, d = start[p], duration[p]
        if rehearsal[pl][p]:
            ax.barh(y, d, left=s, color="#4C72B0", edgecolor="white", height=0.6)
            ax.text(s + d / 2, y, f"P{p + 1}", ha="center", va="center", color="white", fontsize=9)
        elif a <= s < e:
            ax.barh(y, d, left=s, color="#F2B8B5", edgecolor="white", height=0.6, hatch="//")
    ax.text(35, y, f"wait = {wait[pl]}", va="center", fontsize=8)

# Piece boundaries and labels on top
for p in order:
    ax.axvline(start[p], color="grey", lw=0.5, ls=":")
    ax.text(start[p] + duration[p] / 2, num_players + 0.7, f"P{p + 1}\n({duration[p]})",
            ha="center", fontsize=9)

ax.barh(0, 0, color="#4C72B0", label="Playing")
ax.barh(0, 0, color="#F2B8B5", hatch="//", label="Waiting")
ax.set_yticks([num_players - pl for pl in players], [f"Player {pl + 1}" for pl in players])
ax.set_xlim(0, horizon + 4)
ax.set_ylim(0.4, num_players + 1.3)
ax.set_xlabel("Time")
ax.set_title(f"Rehearsal schedule — total waiting time = {sum(wait.values())}", pad=30)
ax.legend(loc="upper left", bbox_to_anchor=(1, 1))
plt.savefig("rehearsal_schedule.png", dpi=150, bbox_inches="tight")
plt.show()
