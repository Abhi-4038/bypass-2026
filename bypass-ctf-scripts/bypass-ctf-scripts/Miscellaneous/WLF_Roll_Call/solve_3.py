from z3 import Int, Solver, Distinct, sat
X = [[Int(f"x{r}{c}") for c in range(6)] for r in range(6)]
s = Solver()
for i in range(6):
    s.add(Distinct(X[i]), Distinct([X[r][i] for r in range(6)]))
    s.add([v >= 1 for v in X[i]] + [v <= 6 for v in X[i]])
for r, c, less in data["horizontal"]:
    s.add(X[r][c] < X[r][c+1] if less else X[r][c] > X[r][c+1])
for r, c, less in data["vertical"]:
    s.add(X[r][c] < X[r+1][c] if less else X[r][c] > X[r+1][c])
for r, c, v in data["givens"]:
    s.add(X[r][c] == v)
assert s.check() == sat
Details that decide the answer
