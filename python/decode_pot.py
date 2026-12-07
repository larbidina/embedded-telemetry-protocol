import sys
import time
import serial
import matplotlib.pyplot as plt

SOF = 0xAA
MAX_PAYLOAD = 32


def crc16_ccitt(data, crc=0xFFFF):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def extract_frames(buf):
    """Extract valid frames from buf. Returns (frames, n_crc_errors)."""
    frames = []
    errors = 0
    while True:
        start = buf.find(bytes([SOF]))
        if start < 0:
            buf.clear()
            break
        del buf[:start]
        if len(buf) < 2:
            break
        length = buf[1]
        if length > MAX_PAYLOAD:
            del buf[0]
            continue
        total = length + 5
        if len(buf) < total:
            break
        body = bytes(buf[1:3 + length])
        crc_rx = (buf[3 + length] << 8) | buf[4 + length]
        if crc16_ccitt(body) == crc_rx:
            frames.append((buf[2], bytes(buf[3:3 + length])))
            del buf[:total]
        else:
            errors += 1
            del buf[0]
    return frames, errors


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "COM3"
    duration = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0

    ser = serial.Serial(port, 115200, timeout=0.1)
    time.sleep(2)  # l'Arduino redemarre a l'ouverture du port
    ser.reset_input_buffer()

    buf = bytearray()
    times, values = [], []
    n_frames = 0
    n_errors = 0
    t0 = None
    end = time.time() + duration

    print(f"Reading {port} for {duration:.0f} s...")
    while time.time() < end:
        buf += ser.read(256)
        frames, err = extract_frames(buf)
        n_errors += err
        for sensor_id, payload in frames:
            if len(payload) != 6:
                continue
            value = (payload[0] << 8) | payload[1]
            ts = int.from_bytes(payload[2:6], "big")
            if t0 is None:
                t0 = ts
            times.append(((ts - t0) & 0xFFFFFFFF) / 1e6)
            values.append(value)
            n_frames += 1
    ser.close()

    print(f"Valid frames: {n_frames}")
    print(f"CRC errors  : {n_errors}")
    if n_frames > 1:
        rate = (n_frames - 1) / (times[-1] - times[0])
        print(f"Measured rate: {rate:.1f} frames/s")

    plt.plot(times, values)
    plt.xlabel("Time (s)")
    plt.ylabel("ADC value (0-1023)")
    plt.title("Potentiometer telemetry")
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    main()
