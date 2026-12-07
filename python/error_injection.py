import random
import sys
from decode_pot import crc16_ccitt, extract_frames

SOF = 0xAA


def make_frame():
    length = random.randint(1, 32)
    fid = random.randint(0, 255)
    payload = bytes(random.getrandbits(8) for _ in range(length))
    body = bytes([length, fid]) + payload
    crc = crc16_ccitt(body)
    frame = bytes([SOF]) + body + bytes([crc >> 8, crc & 0xFF])
    return frame, (fid, payload)


def flip_bits(frame, positions):
    b = bytearray(frame)
    for p in positions:
        b[p // 8] ^= 1 << (p % 8)
    return bytes(b)


def corrupt_flip1(frame):
    return flip_bits(frame, [random.randrange(len(frame) * 8)])


def corrupt_flip2(frame):
    return flip_bits(frame, random.sample(range(len(frame) * 8), 2))


def corrupt_burst(frame):
    nbits = len(frame) * 8
    blen = random.randint(2, 16)
    start = random.randrange(nbits - blen)
    pos = [start, start + blen - 1]
    pos += [start + i for i in range(1, blen - 1) if random.random() < 0.5]
    return flip_bits(frame, pos)


def corrupt_bytes3(frame):
    b = bytearray(frame)
    for i in random.sample(range(len(b)), min(3, len(b))):
        b[i] = (b[i] + random.randint(1, 255)) & 0xFF
    return bytes(b)


def corrupt_drop(frame):
    i = random.randrange(len(frame))
    return frame[:i] + frame[i + 1:]


TESTS = [
    ("1 bit flipped", corrupt_flip1),
    ("2 bits flipped", corrupt_flip2),
    ("burst of 2-16 bits", corrupt_burst),
    ("3 bytes replaced", corrupt_bytes3),
    ("1 byte dropped", corrupt_drop),
]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    random.seed(42)
    frames = [make_frame() for _ in range(n)]

    print(f"{n} frames per error type\n")
    print(f"{'Error type':<22}{'Accepted wrongly':>18}")
    for name, fn in TESTS:
        wrong = 0
        for frame, original in frames:
            buf = bytearray(fn(frame))
            found, _ = extract_frames(buf)
            if any(f != original for f in found):
                wrong += 1
        print(f"{name:<22}{wrong:>18}")

    print(f"\n95% upper bound if 0 accepted: about {3 / n:.2e}")
    print(f"Random-error theory (16-bit CRC): about {2 ** -16:.2e}")


if __name__ == "__main__":
    main()
