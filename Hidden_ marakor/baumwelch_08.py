import csv
import math

with open("/home/nitttr/Downloads/baumwelch_08.csv") as f:
    states, syms, pi, A, B, obs, iters = [], [], {}, {}, {}, {}, 0
    for r, k1, k2, v in csv.reader(f):
        if r == "pi": states.append(k1); pi[k1] = float(v)
        elif r == "A": A[(k1, k2)] = float(v)
        elif r == "B":
            B[(k1, k2)] = float(v)
            if k2 not in syms: syms.append(k2)
        elif r == "O": obs[int(k1)] = v
        elif r == "iterations": iters = int(v)

seq = [obs[t] for t in sorted(obs)]
T = len(seq)
logliks = []

for _ in range(iters):
    alpha = [{s: pi[s] * B[(s, seq[0])] for s in states}]
    for t in range(1, T):
        alpha.append({s: sum(alpha[t - 1][i] * A[(i, s)] for i in states) * B[(s, seq[t])] for s in states})
    P = sum(alpha[-1].values())
    logliks.append(math.log(P))

    beta = [{} for _ in range(T)]
    beta[-1] = {s: 1.0 for s in states}
    for t in range(T - 2, -1, -1):
        beta[t] = {s: sum(A[(s, j)] * B[(j, seq[t + 1])] * beta[t + 1][j] for j in states) for s in states}

    gamma = [{s: alpha[t][s] * beta[t][s] / P for s in states} for t in range(T)]
    xi = [{(i, j): alpha[t][i] * A[(i, j)] * B[(j, seq[t + 1])] * beta[t + 1][j] / P for i in states for j in states} for t in range(T - 1)]

    A = {(i, j): sum(xi[t][(i, j)] for t in range(T - 1)) / (sum(gamma[t][i] for t in range(T - 1)) or 1.0) for i in states for j in states}
    B = {(j, x): sum(gamma[t][j] for t in range(T) if seq[t] == x) / (sum(gamma[t][j] for t in range(T)) or 1.0) for j in states for x in syms}

alpha = [{s: pi[s] * B[(s, seq[0])] for s in states}]
for t in range(1, T):
    alpha.append({s: sum(alpha[t - 1][i] * A[(i, s)] for i in states) * B[(s, seq[t])] for s in states})
logliks.append(math.log(sum(alpha[-1].values())))

with open("baumwelch_08_output.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["record", "key1", "key2", "value"])
    for n, ll in enumerate(logliks):
        w.writerow(["loglik", n, "", f"{ll:.10g}"])
    for s in states:
        w.writerow(["pi", s, "", f"{pi[s]:.10g}"])
    for i in states:
        for j in states:
            w.writerow(["A", i, j, f"{A[(i, j)]:.10g}"])
    for s in states:
        for x in syms:
            w.writerow(["B", s, x, f"{B[(s, x)]:.10g}"])