import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs")
os.makedirs(OUT, exist_ok=True)


def frame_diagram():
    fields = [
        ("SOF", "1 byte", "0xAA", 1.6, "#d9e8fb"),
        ("LEN", "1 byte", "0 to 32", 1.6, "#fde9c9"),
        ("ID", "1 byte", "sensor id", 1.6, "#fde9c9"),
        ("Payload", "LEN bytes", "ADC (2 B) + micros() (4 B)", 4.4, "#e2f2dc"),
        ("CRC-16", "2 bytes", "CCITT", 2.2, "#f6d5d5"),
    ]
    fig, ax = plt.subplots(figsize=(10, 3))
    x = 0.2
    pos = {}
    for name, size, note, w, color in fields:
        ax.add_patch(Rectangle((x, 1.0), w, 1.0, facecolor=color, edgecolor="black"))
        ax.text(x + w / 2, 1.65, name, ha="center", va="center", fontweight="bold")
        ax.text(x + w / 2, 1.3, size, ha="center", va="center", fontsize=8)
        ax.text(x + w / 2, 0.85, note, ha="center", va="top", fontsize=8)
        pos[name] = (x, x + w)
        x += w
    s = pos["LEN"][0]
    e = pos["Payload"][1]

