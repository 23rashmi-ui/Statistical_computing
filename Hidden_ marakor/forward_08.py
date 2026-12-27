import csv


def fmt(val):
    return f"{val:.10g}"


def read_hmm(path):
    states = []
    pi, A, B = {}, {}, {}
    obs = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rec = row["record"].strip()
            k1 = row["key1"].strip()
            k2 = row["key2"].strip()
            val = row["value"].strip()
            if rec == "pi":
                states.append(k1)
                pi[k1] = float(val)
            elif rec == "A":
                A.setdefault(k1, {})[k2] = float(val)
            elif rec == "B":
                B.setdefault(k1, {})[k2] = float(val)
            elif rec == "O":
                obs.append((int(k1), val))
    obs.sort(key=lambda x: x[0])
    return states, pi, A, B, [sym for _, sym in obs]


def run_forward(input_csv, output_csv):
    states, pi, A, B, obs = read_hmm(input_csv)
    T = len(obs)
    alpha = [{s: pi[s] * B[s][obs[0]] for s in states}]

    for t in range(1, T):
        at = {}
        for s in states:
            at[s] = sum(alpha[t - 1][sp] * A[sp][s] for sp in states) * B[s][obs[t]]
        alpha.append(at)

    likelihood = sum(alpha[T - 1][s] for s in states)

    with open(output_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["record", "key1", "key2", "value"])
        for t, at in enumerate(alpha, start=1):
            for s in states:
                w.writerow(["alpha", t, s, fmt(at[s])])
        w.writerow(["likelihood", "", "", fmt(likelihood)])

    print(f"Saved {output_csv} (likelihood = {fmt(likelihood)})")


if __name__ == "__main__":
    run_forward("forward_08.csv", "forward_08_output.csv")
