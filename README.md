# SLO-aware traffic control for SDN multi-tenant edge networks

Code, raw data and figure script for the IEEE Access paper on SLO-aware traffic control in an SDN-based multi-tenant edge network (six KVM guests, Open vSwitch bridge, eBPF/XDP data plane, user-space controller).

The paper compares seven controllers: no control, static rate cap (4500 Mbit/s), the PID controller (K5, K50) and the LQR controller of Biševac et al., the AIMD-based controller (vfrot, proposed), and a hybrid controller (hyb) built from the LQR controller.

## Folders

| Folder | Content |
|---|---|
| `experiments/` | Experiment scripts. `exp46.py` and `run46.sh` run session 1; `exp46h.py` and `run46h.sh` run session 2 (hyb). Earlier scripts (`exp34`–`exp40`, calibration, `controller.py`, `bringup.sh`) are kept for reference. |
| `data/` | Raw results and logs. Files used in the paper: `results_dyn46.csv`, `results_dyn46h.csv`, `ts_dyn46.csv`, `ts_dyn46h.csv`, `exp46.log`, `exp46h.log`. Files with numbers 34–45 belong to earlier experiments. |
| `analysis/` | `plot_figures.py` draws the figures of the paper from the CSV files. `reproduce.py` rebuilds the summary tables and figures of the earlier experiments (exp34–45) from the raw data, without the testbed. |
| `archive/`, `full_testbed_backup/` | Older material, kept for completeness. |
| `environment.txt`, `requirements.txt` | Software versions of the testbed and Python packages. |

## Experiment design

- Testbed: UTM Debian 13 (aarch64, 6 vCPUs) on an Apple M5 MacBook Air; six Alpine 3.22 guests (1 vCPU, 512 MiB each); Open vSwitch 3.5.0 with fq_codel; XDP in generic mode.
- Scenarios: S1 (one flooder), S2 (two flooders), S3 (four flooders, staggered start). Each run lasts 40 s; data are sampled every 0.25 s.
- Six repeats per setting, seed 7.
- Two sessions with a 600 s rest in between. Session 1 (`results_dyn46.csv`, `ts_dyn46.csv`): none, static, PID K5, PID K50, LQR, vfrot. Session 2 (`results_dyn46h.csv`, `ts_dyn46h.csv`): vfrot, LQR, hyb. hyb is compared only with the LQR and vfrot runs of its own session.
- Metrics: SLO score (fraction of 1 s windows in which the worst victim keeps at least 95 % of its reference throughput), total flooder throughput, Jain fairness index over active flooders, host CPU, and p99 ping RTT of victim V2.

## Reproducing the experiments

The experiments need the testbed described above (the six guests and the Open vSwitch bridge, set up with `experiments/bringup.sh`). On the testbed host:

```
bash experiments/run46.sh      # session 1
bash experiments/run46h.sh     # session 2, start after a 600 s rest
```

Each script writes `results_dyn46*.csv`, `ts_dyn46*.csv` and a log file.

## Reproducing the figures

No testbed is needed. Install the packages and run the figure script on the three CSV files:

```
pip install numpy pandas matplotlib
mkdir figs
cp data/results_dyn46.csv data/results_dyn46h.csv data/ts_dyn46h.csv figs/
python3 analysis/plot_figures.py figs
```

The script writes each figure as PDF and PNG into `figs/`. The paper uses Fig. 6 (`fig6_comparison`), Fig. 8 (`fig8_s3_behavior`) and Fig. 9 (`fig9_fairness_cost_latency`). The script also draws the capability matrix and the flip-flop figure, which are not used in the final paper.

## Earlier experiments (exp34–45)

`analysis/reproduce.py` rebuilds the summaries of exp34–45 offline. It needs numpy, scipy, pandas and matplotlib, reads the logs and CSV files in `data/` and the scripts in `experiments/`, and writes its tables and figures to `analysis/output/`. The final results of the paper (exp46) are produced by `plot_figures.py`, as described above.

## Citation

If you use this code or data, please cite the paper (reference to be added after publication).
