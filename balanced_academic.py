"""Balanced Academic Curriculum Problem (BACP) - instance data."""
from ortools.sat.python import cp_model
import matplotlib.pyplot as plt
n_periods = 8
min_load = 10      # minimum academic load (credits) per period
max_load = 24      # maximum academic load (credits) per period
min_courses = 2    # minimum number of courses per period (4 for a tighter instance)
max_courses = 10   # maximum number of courses per period (8 for a tighter instance)

courses = [
    "dew100", "fis100", "hcw310", "iwg101", "mat190", "mat192", "dew101",
    "fis101", "iwi131", "mat191", "mat193", "fis102", "hxwxx1",
    "iei134", "iei141", "mat194",
    "dewxx0", "hcw311", "iei132", "iei133", "iei142", "iei162",
    "iwn170", "mat195", "hxwxx2", "iei231", "iei241", "iei271", "iei281", "iwn261",
    "hfw120", "iei233", "iei238", "iei261", "iei272", "iei273", "iei161", "iei232",
    "iei262", "iei274", "iwi365", "iwn270", "hrw130", "iei218", "iei219", "iei248",
]
print(len(courses))
credit_list = [
    1, 3, 1, 2, 4,
    4, 1, 5, 3, 4,
    4, 5, 1, 3, 3,
    4, 1, 1, 3, 3,
    3, 3, 3, 3, 1,
    4, 4, 3, 3, 3,
    2, 4, 3, 3, 3,
    3, 3, 3, 3, 3,
    3, 3, 2, 3, 3,
    3,
]
credit = dict(zip(courses, credit_list))
# (course, prerequisite): prerequisite must be taken in an earlier period
# Duplicate pairs from the original data have been removed
prereq = [
    ("dew101", "dew100"),
    ("fis101", "fis100"),
    ("fis101", "mat192"),
    ("mat191", "mat190"),
    ("mat193", "mat190"),
    ("mat193", "mat192"),
    ("fis102", "fis101"),
    ("fis102", "mat193"),
    ("iei134", "iwi131"),
    ("iei141", "iwi131"),
    ("mat194", "mat191"),
    ("mat194", "mat193"),
    ("dewxx0", "dew101"),
    ("hcw311", "hcw310"),
    ("iei132", "iei134"),
    ("iei133", "iei134"),
    ("iei142", "iei141"),
    ("mat195", "mat194"),
    ("iei231", "iei134"),
    ("iei241", "iei142"),
    ("iei271", "iei162"),
    ("iei281", "mat195"),
    ("iei233", "iei231"),
    ("iei238", "iei231"),
    ("iei261", "iwn261"),
    ("iei272", "iei271"),
    ("iei273", "iei271"),
    ("iei161", "iwn261"),
    ("iei232", "iei273"),
    ("iei262", "iwn261"),
    ("iei274", "iei273"),
    ("iei219", "iei232"),
    ("iei248", "iei233"),
]

model = cp_model.CpModel()
solver = cp_model.CpSolver()

periods = [p for p in range(n_periods)]
x = {(c,p):model.new_bool_var(f"assign {c}-{p}") for p in periods
     for c in courses}
for c in courses:
    expr = [x[c, p] for p in periods]
    model.add_exactly_one(expr)

for p in periods:
    expr = [x[c,p] for c in courses]
    expr_credit = [x[c,p]*credit[c] for c in courses]

    model.add(cp_model.LinearExpr.Sum(expr) <= max_courses)
    model.add(cp_model.LinearExpr.Sum(expr) >= min_courses)

    model.add(cp_model.LinearExpr.Sum(expr_credit) >= min_load)
    model.add(cp_model.LinearExpr.Sum(expr_credit) <= max_load)

for (c1,c2) in prereq:
    expr_c1 = [p*x[c1,p] for p in periods]
    expr_c2 = [p*x[c2,p] for p in periods]
    model.add(sum(expr_c1) < sum(expr_c2))

for p1 in periods:
    for p2 in periods:
        if p2 == p1+1:
            expr_credit_p1 = [x[c,p1]*credit[c] for c in courses]
            expr_credit_p2 = [x[c,p2]*credit[c] for c in courses]
            model.add(sum(expr_credit_p1) > sum(expr_credit_p2))

max_loading = model.new_int_var(min_load,max_load,"max loading")

for p in periods:
    expr = [x[c,p]*credit[c] for c in courses]
    model.add(sum(expr) <= max_loading)

model.minimize(max_loading)
stat = solver.solve(model)
print(solver.status_name(stat))

# ---------- Plot ----------
fig, ax = plt.subplots(figsize=(14, 7))
loading = []
for p in periods:
    bottom = 0
    loading.append(solver.value(sum([x[c,p]*credit[c] for c in courses])))

    for c in courses:
        if solver.value(x[c, p]):
            ax.bar(p + 1, credit[c], bottom=bottom, edgecolor="white")
            ax.text(p + 1, bottom + credit[c] / 2, c, ha="center", va="center", color="white", fontsize=8)
            bottom += credit[c]
max_l  = max(loading)
ax.axhline(solver.value(max_l), color="green", linestyle=":", label="Optimal max load")
ax.axhline(min_load, color="red", linestyle="--", label="Min load")
ax.set_xlabel("Period")
ax.set_ylabel("Credits")
ax.set_title(f"Balanced Academic Curriculum max = {max(loading)} , min = {min(loading)}")
plt.tight_layout()
plt.xticks(fontweight="bold")
ax.legend()
plt.savefig("max balance strict reduce.png", dpi=150, bbox_inches="tight")
plt.show()
