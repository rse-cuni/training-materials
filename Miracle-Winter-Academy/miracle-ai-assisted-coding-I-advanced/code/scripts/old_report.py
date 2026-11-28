# report script - makes the patient report for the lab meeting
# last edit: 2025 (do not touch, it works)
import csv
import os

f = open("data/cbc_samples.csv")
reader = csv.reader(f)
header = next(reader)
rows = []
for r in reader:
    rows.append(r)
f.close()

# patients
patients = []
for r in rows:
    if r[0] not in patients:
        patients.append(r[0])

out = []
for p in patients:
    n = 0
    wbc_total = 0
    anc_total = 0
    min_hgb = 999
    neutro = 0
    sex = ""
    for r in rows:
        if r[0] == p:
            n = n + 1
            sex = r[1]
            wbc = float(r[4])
            wbc_total = wbc_total + wbc
            anc = wbc * float(r[5]) / 100  # absolute neutrophils
            anc_total = anc_total + anc
            if anc < 1.5:
                neutro = neutro + 1
            if int(r[6]) < min_hgb:
                min_hgb = int(r[6])
    # anaemia: women below 120, men below 130 (g/L)
    if sex == "F":
        if min_hgb < 120:
            anaemic = "yes"
        else:
            anaemic = "no"
    else:
        if min_hgb < 130:
            anaemic = "yes"
        else:
            anaemic = "no"
    out.append([p, sex, n, round(wbc_total / n, 2), round(anc_total / n, 2), min_hgb, neutro, anaemic])

# old version, kept just in case
# for p in patients:
#     print(p)

if not os.path.exists("results"):
    os.mkdir("results")
g = open("results/report.csv", "w", newline="")
w = csv.writer(g, lineterminator="\n")
w.writerow(["patient_id", "sex", "visits", "mean_wbc", "mean_anc", "min_hgb", "neutropenic_visits", "anaemic"])
for o in out:
    w.writerow(o)
g.close()
print("done", len(out))
