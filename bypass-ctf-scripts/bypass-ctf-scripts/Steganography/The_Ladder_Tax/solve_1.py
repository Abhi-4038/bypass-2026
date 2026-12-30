def moment(view, k):
    return sum(int(view[v]) * pow(v, k, 43) for v in range(43)) % 43
Strip 8, for example, has moments 4 to 7 equal to (34, 28, 9, 15), and only slope 31 predicts
those four numbers. The full matching, written as label:slope, is:
9 / 23

 8:31   9:20  10:19  11:18  12:7   13:16  14:21  15:22
16:42  18:24  19:34  20:15  22:23  23:33  24:10  25:40
26:41  27:38  28:29  29:35  30:37  31:27  33:28  34:30
35:8   36:39  38:14  39:32  40:13  41:11  42:12  43:26
