#include <stdint.h>

extern "C" {
#include "frame.h"
}

#define SENSOR_ID 1
#define PERIOD_US 10000UL

static unsigned long next_us;

void setup()
{
    Serial.begin(115200);
    next_us = micros();
}

void loop()
{
    unsigned long now = micros();
    if ((long)(now - next_us) < 0)
        return;
    next_us += PERIOD_US;

    uint16_t v = analogRead(A0);
    uint8_t payload[6];
    payload[0] = v >> 8;
    payload[1] = v & 0xFF;
    payload[2] = now >> 24;
    payload[3] = now >> 16;
    payload[4] = now >> 8;
    payload[5] = now & 0xFF;

    uint8_t out[16];
    size_t n = frame_encode(SENSOR_ID, payload, 6, out, sizeof out);
    Serial.write(out, n);
}
