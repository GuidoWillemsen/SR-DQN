import os
import re
import json
import subprocess
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
start_time = datetime.now()
# ──────────────────────────────────────────────
# filename pattern created by clBeergame.py replicated here to save excel file in logs folder:
# labeli + "-" + str(curGame) + "-player-" + str(k) + "-" + str(m) + ".npy"
# ──────────────────────────────────────────────
PAT = re.compile(r"^(?P<label>.+)-(?P<game>\d+)-player-(?P<player>\d+)-(?P<rep>\d+)\.npy$")

# =========================
# CONFIG overlapping parameters of Guido Research
# =========================
config = {
    'demandDistribution': 2,       # 2 = Sterman step demand (loaded from demandTr2.npy / demandTs2.npy)
    'TLow': 35,                    # Episode length min (weeks)
    'TUp': 35,                     # Episode length max (weeks)
    'Ttest': 35,                   # Test episode length

    'ch1': 0.5,                    # Holding cost Retailer
    'ch2': 0.5,                    # Holding cost Wholesaler
    'ch3': 0.5,                    # Holding cost Distributor
    'ch4': 0.5,                    # Holding cost Manufacturer

    'cp1': 1,                      # Backlog cost Retailer
    'cp2': 1,                      # Backlog cost Wholesaler
    'cp3': 1,                      # Backlog cost Distributor
    'cp4': 1,                      # Backlog cost Manufacturer

    'leadRecItem1': 2,             # Shipment delay to Retailer (from Wholesaler)
    'leadRecItem2': 2,             # Shipment delay to Wholesaler (from Distributor)
    'leadRecItem3': 2,             # Shipment delay to Distributor (from Manufacturer)
    'leadRecItem4': 0,             # Manufacturer production delay (added via leadRecOrder4 bcs of condition in code i.e. leadRecOrder4 > 0 then its value will be assigned to leadRecItem4)

    'leadRecOrder1': 1,            # Mailing delay Retailer → Wholesaler
    'leadRecOrder2': 1,            # Mailing delay Wholesaler → Distributor
    'leadRecOrder3': 1,            # Mailing delay Distributor → Manufacturer
    'leadRecOrder4': 1,            # Production lead time of Manufacturer

    'AOInit1': 4,                  # Initial arriving order at Wholesaler
    'AOInit2': 4,                  # Initial arriving order at Distributor
    'AOInit3': 4,                  # Initial arriving order at Manufacturer

    'ILInit1': 12,                 # Initial inventory Retailer
    'ILInit2': 12,                 # Initial inventory Wholesaler
    'ILInit3': 12,                 # Initial inventory Distributor
    'ILInit4': 12,                 # Initial inventory Manufacturer

    'gameConfig': 3,               # Training configuration: 23 all sterman, (3 means retailer sqdrn remaining all sterman),...(6 mfg sqdrn rest all strm) : 7, 8 and 9 are multi agent disabled in model
    'testRepeatMid': 50,            # Number of test episodes used for averaging performance (20 figures will be generated 1 per each test)
    'maxEpisodesTrain': 60100,     # Training episodes default 60100

    # Booleans: pass as 0/1 to avoid argparse boolean parsing issues
    'ifUsePreviousModel': 0,       # Do NOT load any previous RL model
    'testInterval': 100,         # Test every x training episodes (should be same as training episodes)
    'ifSaveFigure': 1,             # Enable figure generation (saving depends on saveFigIntLow/Up + your savefig code)
    'INFO_print': 1,               # Print results on console

    'ifsaveHistInterval': 1,       # Save history (.npy logs)
    'saveHistInterval': 60100,         # Save every episode history

    'saveFigIntLow': 60100,        # Allow saving figures starting at this curGame (should be same as test intervals)
    'saveFigIntUp': 60101,         # Allow saving figures up to (exclusive) this curGame (should be saveFigIntLow+1 to produce visuals)
}

# =========================
# RUN EXPERIMENT
# =========================
cmd = ['python', 'main.py'] + [f'--{k}={v}' for k, v in config.items()]
print("Running experiment...\n")

result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
output = result.stdout
print(output)

# =========================
# FIND MODEL DIR
# =========================
m = re.findall(r"MODEL dir:\s*(.*)", output)
if m:
    model_dir = Path(m[-1].strip())
else:
    # Fallback: pick newest directory inside log_dir
    log_dir = Path(config.get("log_dir", "./logs/"))
    subdirs = [p for p in log_dir.iterdir() if p.is_dir()]
    if not subdirs:
        raise RuntimeError(f"No run folder found inside log_dir={log_dir}")
    model_dir = Path(max(subdirs, key=lambda p: p.stat().st_mtime))

# =========================
# LOAD PARAMS loaded from html file created in logs generated in RL game (to verfy if correct parameters are passed)
# =========================
with open(model_dir / "params.json") as f:
    params = json.load(f)

c_p = [float(params[f"cp{i}"]) for i in range(1, 5)]
c_h = [float(params[f"ch{i}"]) for i in range(1, 5)]

# =========================
# LOAD + PROCESS .NPY FILES
# =========================
rows = []
for fp in model_dir.glob("*.npy"):
    match = PAT.match(fp.name)
    if not match:
        continue

    label  = match.group("label")
    game   = int(match.group("game"))
    player = int(match.group("player"))
    rep    = int(match.group("rep"))

    arr  = np.load(fp)
    IL   = arr[:, 1].astype(float)
    IO   = arr[:, 3].astype(float)
    I    = np.maximum(0.0,  IL)
    B    = np.maximum(0.0, -IL)
    S    = np.minimum(I + arr[:, 4], B + IO)  # same logic as clBeergame.next()
    sl   = np.divide(S, IO, out=np.zeros_like(S), where=IO > 0)

    total_cost = c_h[player] * I + c_p[player] * B  # ← untouched

    rows.append(pd.DataFrame({
        "Policy":      label,
        "Game":        game,
        "Rep":         rep,
        "Agent":       f"A{player+1}",
        "Cycle":       arr[:, 0],
        "IL":          IL,
        "OO":          arr[:, 2],
        "IO":          IO,
        "AS_t":        arr[:, 4],
        "O":           arr[:, 5],
        "I":           I,
        "B":           B,
        "S":           S,
        "I Cost":      c_h[player] * I,
        "B Cost":      c_p[player] * B,
        "Total Costs": total_cost,  # ← untouched
        "sl":          sl,
    }))
if not rows:
    raise RuntimeError(f"No matching .npy files found in: {model_dir}")

detail = pd.concat(rows, ignore_index=True)

# =========================
# CUMULATIVE COSTS — last (highest) game only = final test
# Dynamically picks max game so works for any testInterval (10, 100, 1000, etc.)
# =========================
last_game = detail["Game"].max()
cum_summary = (
    detail[detail["Game"] == last_game]
    .groupby(["Policy", "Rep"])["Total Costs"]  # sum agents per rep first
    .sum()
    .groupby("Policy")                           # then average across reps
    .mean()
    .to_dict()
)
print(f"\nDEBUG: using Game={last_game}, policies found: {list(cum_summary.keys())}")

# =========================
# EXPORT GUIDO EXCEL (detail sheets)
# =========================
out_xlsx = model_dir / "guido_costs_postprocessed.xlsx"
with pd.ExcelWriter(out_xlsx, engine="openpyxl") as w:
    detail.to_excel(w, index=False, sheet_name="Detail")
    (detail.groupby(["Policy", "Game", "Rep", "Agent"], as_index=False)["Total Costs"]
     .sum().to_excel(w, index=False, sheet_name="CumCost_PerAgent"))
    (detail.groupby(["Policy", "Game", "Rep"], as_index=False)["Total Costs"]
     .sum().rename(columns={"Total Costs": "Total Cost (All Agents)"})
     .to_excel(w, index=False, sheet_name="CumCost_Total"))
print(f"✔ Guido excel saved to: {out_xlsx}")

# =========================
# EXTRACT CMD SUMMARY
# =========================
summary = re.findall(r"SUMMARY;.*", output)[-1]
nums = re.findall(r"\[(.*?)\].*?SUM\s=\s([\d\.]+)", summary)

SRDQN_sum = float(nums[0][1])
RAND_sum  = float(nums[1][1])
STRM_sum  = float(nums[2][1])
BS_sum    = float(nums[3][1])

best_policy = min(
    {"SRDQN": SRDQN_sum, "RAND": RAND_sum, "STRM": STRM_sum, "BS": BS_sum},
    key=lambda k: {"SRDQN": SRDQN_sum, "RAND": RAND_sum, "STRM": STRM_sum, "BS": BS_sum}[k]
)

# =========================
# BUILD ROW FOR beer_experiments.xlsx
# Keys for cum_costs must match labeli in your .npy filenames
# =========================
row = {
    **config,
    "Timestamp":    datetime.now(),
    "SRDQN_SUM":    SRDQN_sum,
    "RAND_SUM":     RAND_sum,
    "STRM_SUM":     STRM_sum,
    "BS_SUM":       BS_sum,
    "Best_Policy":  best_policy,
    # CumCost from last test game only — keys match actual .npy label prefixes
    "DQN_CumCost":  cum_summary.get("DQN",  None),
    "RAND_CumCost": cum_summary.get("RAND", None),
    "Strm_CumCost": cum_summary.get("Strm", None),
    "BS_CumCost":   cum_summary.get("BS",   None),
}

# =========================
# SAVE TO beer_experiments.xlsx
# =========================
excel_path = Path("beer_experiments.xlsx")
df = pd.DataFrame([row])

if excel_path.exists():
    df = pd.concat([pd.read_excel(excel_path), df], ignore_index=True)

df.to_excel(excel_path, index=False)
print(f"✔ Results appended to: {excel_path.resolve()}")
elapsed = datetime.now() - start_time
print(f"Total time: {elapsed}")