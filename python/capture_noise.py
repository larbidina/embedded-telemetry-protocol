import os
import sys
import time
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import serial
from statistics import mean, pstdev
from decode_pot import extract_frames

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs")
os.makedirs(OUT, exist_ok=True)


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "COM3"
    duration = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0

    ser = serial.Serial(port, 115200, timeout=0.1)
    time.sleep(2)
    ser.reset_input_buffer()

    buf = bytearray()
    times, values = [], []
    t0 = None
    end = time.time() + duration
    print(f"Do not touch the potentiometer. Reading {port} for {duration:.0f} s...")
    while time.time() < end:
        buf += ser.read(256)
        frames, _ = extract_frames(buf)
        for _sid, payload in frames:
            if len(payload) != 6:
                continue
            v = (payload[0] << 8) | payload[1]
            ts = int.from_bytes(payload[2:6], "big")
            if t0 is None:
                t0 = ts
            times.append(((ts - t0) & 0xFFFFFFFF) / 1e6)
            values.append(v)
    ser.close()

    if len(values) < 10:
        print("Not enough frames received.")
        return

    m = mean(values)
    sd = pstdev(values)
    lo, hi = min(values), max(values)
    lsb_mv = 5000.0 / 1024
    print(f"Samples : {len(values)}")
    print(f"Mean    : {m:.2f} LSB")
    print(f"Std dev : {sd:.2f} LSB  ({sd * lsb_mv:.1f} mV, assuming 5 V reference)")
    print(f"Min/Max : {lo} / {hi}  (peak-to-peak {hi - lo} LSB)")

    with open(os.path.join(OUT, "noise_run.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_s", "adc"])
        w.writerows(zip(times, values))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4),
                                 gridspec_kw={"width_ratios": [2, 1]})
    a1.plot(times, values, lw=0.8)
    a1.set_xlabel("Time (s)")
    a1.set_ylabel("ADC value (LSB)")
    a1.set_title("Resting potentiometer")
    a1.grid(True)
    a2.hist(values, bins=range(lo, hi + 2), edgecolor="black")
    a2.set_xlabel("ADC value (LSB)")
    a2.set_ylabel("Count")
    a2.set_title(f"mean {m:.1f}, std {sd:.2f} LSB")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "noise_run.png"), dpi=150)
    print("Saved docs/noise_run.png and docs/noise_run.csv")


if __name__ == "__main__":
    main()
