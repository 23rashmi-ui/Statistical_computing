import csv 
import math

with open("/home/nitttr/Downloads/viterbi_08.csv") as f:
    states, pi, A, B, obs = [], {}, {}, {}, {}
    for r, k1, k2, v in csv.reader(f):
        if r == "pi": states.append(k1); pi[k1] = float(v)
        elif r == "A": A[(k1, k2)] = float(v)
        elif r == "B": B[(k1, k2)] = float(v)
        elif r == "O": obs[int(k1)] = v

seq = [obs[t] for t in sorted(obs)]
T = len(seq)
v = [{s: pi[s] * B[(s, seq[0])] for s in states}]
bp = {}
for t in range(1, T):
    vt, bpt = {}, {}
    for s in states:
        score, prev = max(((v[t - 1][i] * A[(i, s)], i) for i in states), key=lambda x: x[0])
        vt[s], bpt[s] = score * B[(s, seq[t])], prev
    v.append(vt)
    bp[t + 1] = bpt

prob, last = max(((v[-1][s], s) for s in states), key=lambda x: x[0])
path = [last]
for t in range(T, 1, -1):
    path.append(bp[t][path[-1]])
path.reverse()

with open("viterbi_08_output.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["record", "key1", "key2", "value"])
    for t in range(T):
        for s in states:
            w.writerow(["v", t + 1, s, f"{v[t][s]:.10g}"])
    for t in range(2, T + 1):
        for s in states:
            w.writerow(["bp", t, s, bp[t][s]])
    for t in range(T):
        w.writerow(["path", t + 1, "", path[t]])
    w.writerow(["path_prob", "", "", f"{prob:.10g}"])