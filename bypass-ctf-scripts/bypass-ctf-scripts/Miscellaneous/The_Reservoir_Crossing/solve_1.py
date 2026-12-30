def sums(v):
    s = np.zeros(1, np.int16)
    for x in v:
        s = np.concatenate([s, s + np.int16(x)])
    return s                              # s[mask] = sum over that subset
Answer. Value 1,500.
1500|B01,B03,B06,B07,B10,B11,B16,B20,B22,B23
Step 6: notes 16 to 20
Note 16: mixed-radix digits in a hidden order
