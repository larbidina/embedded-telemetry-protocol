#ifndef FRAME_H
#define FRAME_H
#include <stdint.h>
#include <stddef.h>

#define FRAME_SOF 0xAA
#define FRAME_MAX_PAYLOAD 32
#define FRAME_OVERHEAD 5

typedef enum {
    FRAME_NONE = 0,
    FRAME_OK,
    FRAME_CRC_ERROR
} frame_status_t;

typedef struct {
    uint8_t state;
    uint8_t raw[2 + FRAME_MAX_PAYLOAD];
    uint8_t idx;
    uint16_t crc_rx;
} frame_decoder_t;

size_t frame_encode(uint8_t id, const uint8_t *payload, uint8_t len,
                    uint8_t *out, size_t out_size);

void frame_decoder_init(frame_decoder_t *d);
frame_status_t frame_decoder_feed(frame_decoder_t *d, uint8_t byte);

uint8_t frame_id(const frame_decoder_t *d);
uint8_t frame_len(const frame_decoder_t *d);
const uint8_t *frame_payload(const frame_decoder_t *d);

#endif
