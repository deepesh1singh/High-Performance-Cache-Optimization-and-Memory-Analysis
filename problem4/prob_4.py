#!/usr/bin/env python3
"""
prob_4.py
Reproduces a plot similar to Fig. 2.9 from Hennessy & Patterson:
  "Energy consumption per read increases as cache size and associativity are increased."

Sweeps:
  Cache sizes     : 16KB, 32KB, 64KB, 128KB, 256KB  (5 sizes)
  Associativities : 1, 2, 4, 8                      (4 ways)
  Total configs   : 20

Directory structure assumed:
  root/
  ├── cacti/              (contains cacti binary)
  └── prob_4_assgn_2/     (run this script from here)

Dependencies:
    - matplotlib
    - numpy

Usage:
  python3 prob_4.py > prob_4.log
"""

import os
import sys
import re
import subprocess
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# ── Paths ──────────────────────────────────────────────────────────────────────
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
CACTI_DIR    = os.path.abspath(os.path.join(SCRIPT_DIR, "../cacti"))
CACTI_BIN    = "./cacti"   # relative to CACTI_DIR (run from there)
BASE_CFG     = os.path.join(SCRIPT_DIR, "cache.cfg")
CFG_DIR      = os.path.join(SCRIPT_DIR, "configs_prob4")

# ── Sweep parameters ───────────────────────────────────────────────────────────
CACHE_SIZES = [16*1024, 32*1024, 64*1024, 128*1024, 256*1024]
ASSOC_LIST  = [1, 2, 4, 8]
SIZE_LABELS = ["16 KB", "32 KB", "64 KB", "128 KB", "256 KB"]

os.makedirs(CFG_DIR, exist_ok=True)

# ── Load base config and clean inline comments ────────────────────────────────
def load_base_cfg(path):
    with open(path, 'r') as f:
        lines = f.readlines()
    cleaned = []
    for line in lines:
        stripped = line.rstrip()
        if not stripped.startswith('//') and not stripped.startswith('#'):
            # Remove trailing inline comments
            stripped = re.sub(r'\s*//.*$', '', stripped)
        cleaned.append(stripped + '\n')
    return cleaned

# ── Write config for a specific size and associativity ────────────────────────
def write_cfg(filepath, cache_size, assoc, base_lines):
    out = []
    for line in base_lines:
        s = line.strip()
        if s.startswith('-size (bytes)'):
            out.append(f'-size (bytes) {cache_size}\n')
        elif s.startswith('//-size'):
            out.append(line)
        elif s.startswith('-associativity'):
            out.append(f'-associativity {assoc}\n')
        elif s.startswith('//-associativity'):
            out.append(line)
        else:
            out.append(line)
    with open(filepath, 'w') as f:
        f.writelines(out)

# ── Run CACTI ─────────────────────────────────────────────────────────────────
def run_cacti(cfg_path, out_path):
    try:
        with open(out_path, 'w') as outfile:
            subprocess.run(
                [CACTI_BIN, "-infile", cfg_path],
                stdout=outfile, stderr=subprocess.STDOUT,
                timeout=60, cwd=CACTI_DIR
            )
        with open(out_path, 'r') as f:
            return f.read()
    except subprocess.TimeoutExpired:
        return ""
    except FileNotFoundError:
        print(f"ERROR: CACTI binary not found at '{CACTI_BIN}'", file=sys.stderr)
        sys.exit(1)

# ── Parse dynamic read energy ─────────────────────────────────────────────────
def parse_read_energy(output):
    match = re.search(r'Total dynamic read energy per access \(nJ\):\s*([\d.]+)', output)
    return float(match.group(1)) if match else None

# ── Main ──────────────────────────────────────────────────────────────────────
print("=" * 70)
print("prob_4.py  —  CACTI sweep for Fig 2.9 (Read Energy vs Cache Size)")
print("=" * 70)

base_lines = load_base_cfg(BASE_CFG)

print(f"\nGenerating {len(CACHE_SIZES) * len(ASSOC_LIST)} configurations...\n")
print(f"{'#':<6} {'Cache Size':<12} {'Assoc':<8} {'Read Energy (nJ)'}")
print("-" * 45)

results = {a: [] for a in ASSOC_LIST}
count = 0

for assoc in ASSOC_LIST:
    for size in CACHE_SIZES:
        count += 1
        size_kb = size // 1024
        cfg_path = os.path.join(CFG_DIR, f"cache_{size_kb}KB_assoc{assoc}.cfg")
        out_path = os.path.join(CFG_DIR, f"cache_{size_kb}KB_assoc{assoc}.cfg.out")

        write_cfg(cfg_path, size, assoc, base_lines)
        output = run_cacti(cfg_path, out_path)
        read_energy = parse_read_energy(output)

        if read_energy is None:
            print(f"  WARNING: Could not parse read energy for {size_kb}KB assoc={assoc}", file=sys.stderr)
            read_energy = float('nan')

        results[assoc].append(read_energy)
        print(f"[{count:<3}]  {str(size_kb)+'KB':<12} {assoc:<8} {read_energy:.6f} nJ")

# ── Summary table ─────────────────────────────────────────────────────────────
print("\n")
print("=" * 70)
print("SUMMARY TABLE — Dynamic Read Energy (nJ)")
print("=" * 70)
print(f"{'Cache Size':<12}" + "".join(f"{'Assoc-'+str(a):<16}" for a in ASSOC_LIST))
print("-" * (12 + 16 * len(ASSOC_LIST)))
for i, size in enumerate(CACHE_SIZES):
    row = f"{str(size//1024)+'KB':<12}"
    for assoc in ASSOC_LIST:
        row += f"{results[assoc][i]:<16.6f}"
    print(row)

# ── Plot ──────────────────────────────────────────────────────────────────────
x      = np.arange(len(SIZE_LABELS))
width  = 0.18
colors = ['#1a1a1a', '#aaaaaa', '#555555', '#cccccc']

fig, ax = plt.subplots(figsize=(10, 6))
for idx, assoc in enumerate(ASSOC_LIST):
    ax.bar(x + (idx - 1.5) * width, results[assoc], width,
           label=f"{assoc}-way", color=colors[idx], edgecolor='black')

ax.set_xlabel("Cache size", fontsize=12)
ax.set_ylabel("Dynamic read energy per access (nJ)", fontsize=12)
ax.set_title("Fig 2.9 — Read Energy vs Cache Size and Associativity\n(CACTI 7.0, 90nm, 64-byte blocks, single bank)", fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels(SIZE_LABELS)
ax.legend(title="Associativity")
ax.yaxis.grid(True, linestyle='--', alpha=0.7)
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig("prob_4_plot.png", dpi=150)
print(f"\nPlot saved to: prob_4_plot.png")
print("=" * 70)