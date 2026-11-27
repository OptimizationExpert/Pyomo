"""
==========================================================================
Developed by: Dr. Alireza Soroudi
 Website     : https://optexpert.org/
 Contact     : https://t.me/pypyid
 udemy courses :
 ORTools --> https://www.udemy.com/course/ortools-course/?couponCode=ORTOOLSNOV26


Problem
https://dmcommunity.org/challenges/2026-11-moq-replenishment-trap/
-------
"""

from ortools.sat.python import cp_model
import matplotlib.pyplot as plt
import numpy as np

model = cp_model.CpModel()
solver = cp_model.CpSolver()
demand = {1: 8, 2: 22, 3: 9, 4: 23, 5: 12}
Times = [t for t in range(1, 6)]
soc0 = 9  # initial inventory

Pe = {t: model.new_int_var(0, 20, f"PE {t}") for t in Times}
Ue = {t: model.new_bool_var(f"UE {t}") for t in Times}
Pr = {t: model.new_int_var(0, 20, f"Pr {t}") for t in Times}
Ur = {t: model.new_bool_var(f"Ur {t}") for t in Times}
soc = {t: model.new_int_var(0, 35, f"PE {t}") for t in Times}

for t in Times:
    model.add(Pe[t] <= Ue[t] * 20)
    model.add(Pe[t] >= Ue[t] * 5)
    model.add(Pr[t] <= Ur[t] * 30)
    model.add(Pr[t] >= Ur[t] * 12)

    if t == 1:
        u0 = 9
        pr0 = 0
    else:
        u0 = soc[t - 1]
        pr0 = Pr[t - 1]
    model.add(soc[t] == u0 + Pe[t] + pr0 - demand[t])

of = [8 * Pe[t] + 20 * Ue[t] + 5 * Pr[t] + 55 * Ur[t] + soc[t] for t in Times]
model.minimize(sum(of))
stat = solver.Solve(model)
print(solver.status_name(stat))

# ---------------- Results ----------------
pe = np.array([solver.value(Pe[t]) for t in Times])
pr = np.array([solver.value(Pr[t]) for t in Times])
ue = np.array([solver.value(Ue[t]) for t in Times])
ur = np.array([solver.value(Ur[t]) for t in Times])
inv = np.array([solver.value(soc[t]) for t in Times])
dem = np.array([demand[t] for t in Times])

cost_var = int(8 * pe.sum() + 5 * pr.sum())
cost_fix = int(20 * ue.sum() + 55 * ur.sum())
cost_hold = int(inv.sum())
total = int(solver.objective_value)

print(f"{'t':>3}{'Demand':>8}{'Pe':>6}{'Pr':>6}{'soc':>6}")
for i, t in enumerate(Times):
    print(f"{t:>3}{dem[i]:>8}{pe[i]:>6}{pr[i]:>6}{inv[i]:>6}")
print(f"Total cost = {total}  (variable {cost_var}, fixed {cost_fix}, holding {cost_hold})")

# ---------------- Plot ----------------
plt.rcParams.update({"font.size": 12})
fig, (ax1, ax2, ax3) = plt.subplots(
    1, 3, figsize=(17, 5), gridspec_kw={"width_ratios": [2, 1.5, 1]}
)
x = np.arange(len(Times))
labels = [f"t{t}" for t in Times]

# 1) Production vs demand
ax1.bar(x, pe, width=0.5, color="#2a78d6", label="Pe (unit E, 5-20)")
ax1.bar(x, pr, width=0.5, bottom=pe, color="#eb6834", label="Pr (unit R, 12-30)")
ax1.plot(x, dem, "k--o", lw=2, label="Demand")
for i in range(len(x)):
    if pe[i] + pr[i] > 0:
        ax1.text(x[i], pe[i] + pr[i] + 0.8, str(pe[i] + pr[i]), ha="center")
ax1.set_xticks(x, labels)
ax1.set_ylabel("Units")
ax1.set_title("Production vs demand")
ax1.set_ylim(0, max((pe + pr).max(), dem.max()) * 1.25)
ax1.legend(frameon=False, loc="upper left", ncol=3)
ax1.grid(axis="y", alpha=0.3)

# 2) Inventory trajectory (including initial stock)
x_inv = np.arange(len(Times) + 1)
inv_full = np.concatenate(([soc0], inv))
ax2.bar(x_inv, inv_full, width=0.5, color="#1baf7a")
for i, v in enumerate(inv_full):
    ax2.text(x_inv[i], v + 0.2, str(v), ha="center")
ax2.set_xticks(x_inv, ["t0"] + labels)
ax2.set_ylabel("Units")
ax2.set_ylim(0, inv_full.max() * 1.2 + 1)
ax2.set_title("End-of-period inventory (soc)")
ax2.grid(axis="y", alpha=0.3)

# 3) Cost breakdown
parts = [cost_var, cost_fix, cost_hold]
ax3.bar(["Variable", "Fixed", "Holding"], parts,
        color=["#6250d6", "#eda100", "#1baf7a"], width=0.5)
for i, v in enumerate(parts):
    ax3.text(i, v + 5, str(v), ha="center")
ax3.set_ylim(0, max(parts) * 1.15)
ax3.set_title(f"Cost breakdown (total = {total})")
ax3.grid(axis="y", alpha=0.3)

for ax in (ax1, ax2, ax3):
    ax.spines[["top", "right"]].set_visible(False)

fig.suptitle(f"Two-unit lot sizing - CP-SAT ({solver.status_name(stat)})")
plt.tight_layout()
plt.savefig("lot_sizing_solution.png", dpi=150)
plt.show()
