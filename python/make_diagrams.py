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
    ax.annotate("", xy=(s, 2.4), xytext=(e, 2.4),
                arrowprops=dict(arrowstyle="<->"))
    ax.text((s + e) / 2, 2.55, "CRC-16 computed over LEN, ID and payload",
            ha="center", fontsize=9)
    ax.set_xlim(0, x + 0.2)
    ax.set_ylim(0.3, 3.0)
    ax.axis("off")
    ax.set_title("Frame format (total size = LEN + 5 bytes)")
    fig.savefig(os.path.join(OUT, "frame_format.png"), dpi=150,
                bbox_inches="tight")
    plt.close(fig)


def setup_diagram():
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.add_patch(Rectangle((0, 0.8), 1.4, 2.4, facecolor="#e2f2dc", edgecolor="black"))
    ax.text(0.7, 2.0, "Potentio-\nmeter", ha="center", va="center", fontweight="bold")
    ax.add_patch(Rectangle((3.2, 0.5), 3.0, 3.0, facecolor="#d9e8fb", edgecolor="black"))
    ax.text(4.7, 2.0, "Arduino Uno\nATmega328P\n10-bit ADC\n100 Hz sampling",
            ha="center", va="center", fontweight="bold")
    ax.add_patch(Rectangle((8.4, 1.1), 2.6, 1.8, facecolor="#fde9c9", edgecolor="black"))
    ax.text(9.7, 2.0, "PC\nPython decoder\nCRC check + plot",
            ha="center", va="center", fontweight="bold")
    wires = [(3.0, "5V", "supply"), (2.0, "A0", "signal"), (1.0, "GND", "ground")]
    for y, pin, label in wires:
        ax.plot([1.4, 3.2], [y, y], color="black")
        ax.text(3.35, y, pin, va="center", fontsize=9)
        ax.text(2.3, y + 0.08, label, ha="center", va="bottom", fontsize=8)
    ax.annotate("", xy=(8.4, 2.0), xytext=(6.2, 2.0),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(7.3, 2.15, "USB serial\n115200 baud\nframes", ha="center",
            va="bottom", fontsize=8)
    ax.set_xlim(-0.3, 11.3)
    ax.set_ylim(0.2, 3.8)
    ax.axis("off")
    ax.set_title("Test setup")
    fig.savefig(os.path.join(OUT, "setup.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    frame_diagram()
    setup_diagram()
    print("Saved docs/frame_format.png and docs/setup.png")
