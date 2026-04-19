# Code Changes Documentation

## Overview
This document describes changes made to the original codebase  to produce the final version to create better visuals .


## 1. `plotting.py`

### Change 1: Removed `plt.hold(True)`
**Original:**
```python
plt.hold(True)
```
**Modified:** Line removed entirely.

**Why:** `plt.hold()` was deprecated and removed in modern Matplotlib versions, causing an `AttributeError` crash.

### Change 2: Improved `savePlot()` — Legend, layout and figure quality
**Original:**
```python
legend = plt.legend(bbox_to_anchor=(-1.4, -.165, 1., -.102), shadow=True, ncol=4)
plt.subplots_adjust(left=None, bottom=None, right=None, top=None, wspace=.5, hspace=.5)
plt.savefig(os.path.join(config.model_dir,'saved_figures/') + str(curGame)+ '-' + str(m)+'.pdf', format='pdf')
print("figure"+str(curGame)+".pdf saved in folder \"saved_figures\"")
plt.close(curGame)
```
**Modified:**
```python
handles = []
labels = []
for ax in plt.gcf().axes:
    h, l = ax.get_legend_handles_labels()
    handles.extend(h)
    labels.extend(l)
    if ax.get_legend():
        ax.get_legend().remove()

by_label = dict(zip(labels, handles))
plt.figlegend(by_label.values(), by_label.keys(), loc='lower center', ncol=4, frameon=True, bbox_to_anchor=(0.5, 0.0))
plt.gcf().set_size_inches(18, 12)
plt.subplots_adjust(top=0.85, bottom=0.08, wspace=0.5, hspace=0.6)
out_file = os.path.join(config.model_dir, 'saved_figures', str(curGame) + '-' + str(m) + '.pdf')
plt.savefig(out_file, format='pdf', bbox_inches='tight', dpi=300)
print("figure saved:", out_file)
plt.close(curGame)
```
**Why:**
- Original `bbox_to_anchor` legend coordinates were broken in modern Matplotlib — legend was clipped or placed off-screen.
- `ax.get_legend().remove()` clears subplot-level auto-legends created by Matplotlib when `label=` is passed to `plt.plot()`, preventing duplicate legends.
- Single `figlegend` placed at the bottom (`loc='lower center'`) so it does not overlap with the `suptitle` summary text at the top.
- `top=0.85` in `subplots_adjust` creates enough room for the suptitle without overlapping the legend.
- `set_size_inches(18, 12)` makes the canvas larger so subplots are readable.
- `bbox_inches='tight'` + `dpi=300` ensures labels and scales are never cut off and output quality is high.

---
---

## 2. `main.py`

### Change 1: Added matplotlib LaTeX rendering lines
**Original :** These lines did not exist.

**Modified ** added:
```python
import matplotlib as mpl
mpl.rcParams['text.usetex'] = False
```
**Why:** `clBeergame.py` sets `rc('text', usetex=True)` which enables LaTeX rendering globally. This was added in `main.py` to explicitly override that and disable LaTeX rendering, avoiding potential crashes on systems where LaTeX is not installed.

---

## Summary Table

| File | What Changed | Why |
|---|---|---|
| `plotting.py` | Removed `plt.hold(True)` | Deprecated in modern Matplotlib, caused crash |
| `plotting.py` | Rewrote legend and save logic in `savePlot()` | Old legend coordinates broken, poor output quality |
| `main.py` | Added `mpl.rcParams['text.usetex'] = False` | Overrides `clBeergame.py` LaTeX setting to prevent crashes on systems without LaTeX |
