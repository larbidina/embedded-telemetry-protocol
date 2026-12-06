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
