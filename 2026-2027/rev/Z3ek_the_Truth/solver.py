from z3 import *

s = Solver()

# 21 characters
f = [BitVec(f'f{i}', 8) for i in range(21)]

# fixed prefix/suffix
s.add(f[0] == ord('s'))
s.add(f[1] == ord('u'))
s.add(f[2] == ord('d'))
s.add(f[3] == ord('o'))
s.add(f[4] == ord('{'))
s.add(f[20] == ord('}'))

# original constraints
s.add(f[5] + f[6] == 156)
s.add(f[6] ^ f[7] == 12)
s.add(f[7] + f[8] == 185)
s.add(f[8] ^ f[9] == 105)
s.add(f[9] + f[10] == 146)
s.add(f[10] ^ f[11] == 108)
s.add(f[11] + f[12] == 137)
s.add(f[12] ^ f[13] == 101)
s.add(f[13] + f[14] == 129)
s.add(f[14] ^ f[15] == 17)
s.add(f[15] + f[16] == 165)
s.add(f[16] ^ f[17] == 19)
s.add(f[17] + f[18] == 163)
s.add(f[18] ^ f[19] == 113)

s.add(f[5] ^ 0x12 == 0x5b)
s.add(f[8] * 3 == 270)
s.add(f[9] + f[11] == 102)
s.add(f[12] - f[13] == 35)
s.add(f[16] ^ f[18] == 8)
s.add(f[17] * 2 == 170)

# printable constraint
for i in range(21):
    s.add(f[i] >= 32, f[i] <= 126)

if s.check() == sat:
    m = s.model()
    flag = ''.join(chr(m[f[i]].as_long()) for i in range(21))
    print("Flag:", flag)
else:
    print("No solution")