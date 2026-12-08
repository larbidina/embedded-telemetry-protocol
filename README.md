# Embedded Telemetry Protocol

A lightweight framed serial protocol in C, with CRC-16 error detection and a ring buffer, designed for microcontrollers (ATmega328P) and tested on PC.

## Frame format

| Field | Size | Description |
|-------|------|-------------|
| SOF | 1 byte | Start marker, 0xAA |
| LEN | 1 byte | Payload length (0 to 32) |
| ID | 1 byte | Sensor or channel identifier |
| Payload | LEN bytes | Data |
| CRC-16 | 2 bytes | CRC-16-CCITT over LEN, ID and payload |

The receiver is a byte-by-byte state machine. After a corrupted frame or line noise, it resynchronizes on the next SOF byte.

## Modules

- `crc16.c/.h`: CRC-16-CCITT (polynomial 0x1021, initial value 0xFFFF)
- `ringbuf.c/.h`: fixed-size FIFO buffer without dynamic allocation
- `frame.c/.h`: frame encoder and streaming decoder

## Build and test

    make test

Requires gcc and make. Tests cover:

- CRC check value (0x29B1 for "123456789")
- ring buffer overflow, FIFO order and index wrap-around
- valid frame, corrupted byte detection, resynchronization after noise, back-to-back frames, empty payload, invalid input

## Roadmap

- [ ] Send frames from an Arduino Uno (potentiometer on A0)
- [ ] Python decoder with live plot (pyserial)
- [ ] Error-injection benchmark: detection rate and throughput

## Results

### Live test (Arduino Uno, potentiometer on A0)

| Metric | Value |
|--------|-------|
| Duration | 10 s |
| Valid frames | 1005 |
| CRC errors | 0 |
| Measured rate | 100.0 frames/s |
| Frame size | 11 bytes (about 1.1 kB/s at 115200 baud) |

### Error injection (20,000 frames per type, Python)

| Error type | Frames accepted wrongly |
|------------|-------------------------|
| 1 bit flipped | 0 |
| 2 bits flipped | 0 |
| Burst of 2-16 bits | 0 |
| 3 bytes replaced | 0 |
| 1 byte dropped | 0 |

With zero failures out of 20,000 trials, the undetected-error rate is below 1.5e-4 (95% confidence). For random errors, the theoretical rate of a 16-bit CRC is 2^-16, about 1.5e-5, which is consistent with this result.

Run it yourself:

    python python/error_injection.py 20000

## Diagrams

![Frame format](docs/frame_format.png)

![Test setup](docs/setup.png)

## Diagrams

![Frame format](docs/frame_format.png)

![Test setup](docs/setup.png)
