from brisart_security.primitives import MASK64, ROUND_CONSTANTS, ROUND_INDEX_CONSTANT, _permute_loop, permute

a = [ROUND_CONSTANTS[0]] + [0] * 14 + [ROUND_INDEX_CONSTANT]
b = list(a)
b[1] = b[3] = b[5] = b[7] = MASK64

for rounds in (1, 32):
    x, y = list(a), list(b)
    permute(x, rounds)
    permute(y, rounds)
    print(rounds, "rounds, compiled:", x == y)
    x, y = list(a), list(b)
    _permute_loop(x, rounds)
    _permute_loop(y, rounds)
    print(rounds, "rounds, loop form:", x == y)

print("inputs differ:", a != b, "| same capacity words:", a[8:] == b[8:])