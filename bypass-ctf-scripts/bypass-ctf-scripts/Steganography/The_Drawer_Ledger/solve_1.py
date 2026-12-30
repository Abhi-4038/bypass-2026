def cost(i):
        (r, c), (A, B, C), (a, b, g) = divmod(i, 16), val[i], group[i]
        _, mA, mB, mC, _ = rec[i]
        return ((mA * 131 + mB * 137 + mC * 149 + a * 73 + b * 193 + g * 211)
                ^ (r * 257 + c * 19 + A * 37 + B * 41 + C * 43)) % 65521
    model, rules = cp_model.CpModel(), defaultdict(list)
    pick = [model.NewBoolVar("") for _ in range(256)]
    for i in range(256):
        rules["row", i // 16].append(pick[i])
        rules["col", i % 16].append(pick[i])
        for t in range(3):
            rules["grp", t, group[i][t]].append(pick[i])
            rules["sym", t, val[i][t]].append(pick[i])
    for vs in rules.values():
        model.AddExactlyOne(vs)
    model.Minimize(sum(cost(i) * pick[i] for i in range(256)))
r
c
A
B
C
gA
gB
gC
0
7
7
11
7
13
14
14
1
5
5
6
8
5
11
8
2
8
11
12
11
12
12
12
3
6
1
7
4
14
8
3
4
3
14
13
6
6
1
5
5
9
3
3
9
11
6
10
6
2
13
2
13
0
3
13
7
12
15
9
3
10
9
2
8
14
6
0
1
3
0
4
9
10
9
10
10
8
10
0
10
1
12
1
15
15
7
1
11
11
4
14
14
4
2
9
12
4
8
4
0
9
13
7
13
15
10
5
12
1
15
11
14
0
0
15
5
7
5
6
15
13
2
8
2
2
4
15
Check. The solver proves the minimum
total cost is 467324, the exact
minimum_cost stated in the data.
The table lists the selected squares in row
order. Every column of the table contains
