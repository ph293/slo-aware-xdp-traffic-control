#!/bin/sh
# usage: ./run46h.sh R   (R repeats, default 6; 600 s rest after every repeat except the last, inside exp46h.py)
# exp46: adds three baselines to exp45's comparison, in exp45's scenarios S1-S3 (seed 7, 40 s runs, same SLO metrics):
#        no control (none), a fixed cap of 4500 Mbit/s per flooder (static S4500), and the PID controller of Bisevac et al.
#        (Smart Cities 2026, 9, 91) with its published gains (pid T40_K5) and with the gains x10 (pid T40_K50), next to
#        vfrot 0.8_1_2_0.94 (reference of the paired tests) and lqr_orig T40_paperK.
#        Per repeat and scenario: reference (2 x 20 s + V2 ping), one alone slot, 6 configs shuffled -> 21 slots,
#        ~19 min/repeat; R=6 ~ 2.8 h in total including 5 x (600 + 45) s rest.
# Same refusals as run45.sh. Summary: end of exp46h.log, or offline with python3 exp46h.py --summary results_dyn46h.csv
cd "$(dirname "$0")"
if pgrep -f "python3 -u exp46h.py" >/dev/null; then echo "exp46h.py is already running"; exit 1; fi
if pgrep -f "python3 -u exp44.py" >/dev/null; then echo "exp44.py is running; wait for it to finish"; exit 1; fi
if pgrep -f "python3 -u exp43.py" >/dev/null; then echo "exp43.py is running; wait for it to finish"; exit 1; fi
if pgrep -f "calib42.py" >/dev/null; then echo "calib42.py is running; wait for it to finish"; exit 1; fi
for f in results_dyn46h.csv ts_dyn46h.csv ref_victim46h.txt exp46h.log; do
  if [ -e "$f" ]; then echo "REFUSING TO START: $f already exists (move or delete it first; exp46h never appends)"; exit 1; fi
done
n=$(nproc)
if [ "$n" != 6 ]; then echo "REFUSING TO START: nproc = $n, exp46h requires exactly 6 (continues exp39-exp44 on the 6 vCPU host VM)"; exit 1; fi
echo "host CPUs: $n"
if [ ! -e calib42_result.json ]; then echo "REFUSING TO START: calib42_result.json not found (run ./calibrate42.sh first)"; exit 1; fi
missing=0
for p in 5201 5202 5203 5204 5205 5206; do
  if ! ss -ltnH | awk '{print $4}' | grep -q ":$p\$"; then echo "no iperf3 server listening on host port $p; start it first: iperf3 -s -D -p $p"; missing=1; fi
done
[ "$missing" = 0 ] || exit 1
python3 -B -c "import exp46h as exp46; d = exp46.load_calib(); k = exp46.check_gain_sign(exp46.calib_gain(d), 're-identified lqr_orig (ZOH, T60)'); print(f'calibration: verdict {d[\"verdict\"]}, cpu_ref {d[\"cpu_ref\"]:.2f} %, tau {d[\"tau\"]:.3f} s, b {d[\"b\"]:.3f}; re-identified K (ZOH, T60) = [{k[0]:.4f}, {k[1]:.4f}] (K[0] < 0: OK); T40 target {0.4 * d[\"cpu_ref\"]:.2f} %, S3 V2 vhost check >= {exp46.S3_VH_MIN_FRAC * 0.4 * d[\"cpu_ref\"]:.2f} %')" || exit 1
python3 -B -c "import exp46h as exp46; exp46.check_static(); c = exp46.load_calib(); exp46.setup_configs(exp46.all_configs(), c); print('configs: ' + '; '.join(s + ' ' + ', '.join(m + ' ' + p for m, p in exp46.SCEN_CONFIGS[s]) for s in exp46.SCENARIOS) + f'; S3 V2 rate {exp46.V2_RATE_S3:g} Gbit/s')" || exit 1
python3 -B -c "import exp46h as exp46; n, p, t = exp46.expected_duration(${1:-6}); _, pm, tm = exp46.measured_duration(${1:-6}); print(f'planned: ${1:-6} repeats x {n} slots (3 scenarios x (1 alone + 3 configs)) + 3 references, ~{pm / 60:.1f} min/repeat at exp43 measured rate (nominal ~{p / 60:.1f}; budget {exp46.BUDGET_MIN_PER_REP:g}: ' + ('fits' if pm <= exp46.BUDGET_MIN_PER_REP * 60 else 'DOES NOT FIT') + f') + {${1:-6} - 1} x ({exp46.SESSION_REST_S} + {exp46.COOLDOWN}) s rest ~ {tm / 3600:.2f} h (nominal ~{t / 3600:.2f} h)')" || exit 1
sudo -v || exit 1   # cache sudo credentials now; exp46h.py uses sudo -n and never prompts
nohup python3 -u exp46h.py "${1:-6}" > exp46h.log 2>&1 &
echo "started exp46h.py (pid $!), logging to exp46h.log"
