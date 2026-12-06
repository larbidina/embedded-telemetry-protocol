#include "frame.h"
#include "crc16.h"

enum { S_SOF = 0, S_LEN, S_ID, S_PAYLOAD, S_CRC_HI, S_CRC_LO };

size_t frame_encode(uint8_t id, const uint8_t *payload, uint8_t len,
                    uint8_t *out, size_t out_size)
{
    if (len > FRAME_MAX_PAYLOAD)
        return 0;
    if (out_size < (size_t)len + FRAME_OVERHEAD)
        return 0;
    if (len > 0 && payload == NULL)
        return 0;

    out[0] = FRAME_SOF;
    out[1] = len;
    out[2] = id;
    for (uint8_t i = 0; i < len; i++)
        out[3 + i] = payload[i];

    uint16_t crc = crc16_ccitt(&out[1], (size_t)len + 2);
    out[3 + len] = (uint8_t)(crc >> 8);
    out[4 + len] = (uint8_t)(crc & 0xFF);
    return (size_t)len + FRAME_OVERHEAD;
}

void frame_decoder_init(frame_decoder_t *d)
{
    d->state = S_SOF;
    d->idx = 0;
    d->crc_rx = 0;
}

frame_status_t frame_decoder_feed(frame_decoder_t *d, uint8_t b)
{
    switch (d->state) {
    case S_SOF:
        if (b == FRAME_SOF)
            d->state = S_LEN;
        break;
    case S_LEN:
        if (b > FRAME_MAX_PAYLOAD) {
            d->state = S_SOF;
        } else {
            d->raw[0] = b;
            d->state = S_ID;
        }
        break;
    case S_ID:
        d->raw[1] = b;
        d->idx = 0;
        d->state = (d->raw[0] == 0) ? S_CRC_HI : S_PAYLOAD;
        break;
    case S_PAYLOAD:
        d->raw[2 + d->idx] = b;
        d->idx++;
        if (d->idx == d->raw[0])
            d->state = S_CRC_HI;
        break;
    case S_CRC_HI:
        d->crc_rx = (uint16_t)((uint16_t)b << 8);
        d->state = S_CRC_LO;
        break;
    case S_CRC_LO:
        d->crc_rx |= b;
        d->state = S_SOF;
        if (crc16_ccitt(d->raw, (size_t)d->raw[0] + 2) == d->crc_rx)
            return FRAME_OK;
        return FRAME_CRC_ERROR;
    default:
        d->state = S_SOF;
        break;
    }
    return FRAME_NONE;
}

uint8_t frame_id(const frame_decoder_t *d)
{
    return d->raw[1];
}

uint8_t frame_len(const frame_decoder_t *d)
{
    return d->raw[0];
}

const uint8_t *frame_payload(const frame_decoder_t *d)
{
    return &d->raw[2];
}
