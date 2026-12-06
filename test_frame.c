#include <stdio.h>
#include <assert.h>
#include "frame.h"

static frame_status_t feed_all(frame_decoder_t *d, const uint8_t *buf, size_t n)
{
    frame_status_t st = FRAME_NONE;
    for (size_t i = 0; i < n; i++) {
        frame_status_t r = frame_decoder_feed(d, buf[i]);
        if (r != FRAME_NONE)
            st = r;
    }
    return st;
}

int main(void)
{
    frame_decoder_t d;
    uint8_t buf[64];
    uint8_t pl[3] = {1, 2, 3};
    size_t n;

    /* 1. trame valide */
    frame_decoder_init(&d);
    n = frame_encode(7, pl, 3, buf, sizeof buf);
    assert(n == 8);
    assert(feed_all(&d, buf, n) == FRAME_OK);
    assert(frame_id(&d) == 7);
    assert(frame_len(&d) == 3);
    assert(frame_payload(&d)[0] == 1 && frame_payload(&d)[2] == 3);

    /* 2. un octet corrompu : le CRC doit le detecter */
    frame_decoder_init(&d);
    n = frame_encode(7, pl, 3, buf, sizeof buf);
    buf[4] ^= 0x01;
    assert(feed_all(&d, buf, n) == FRAME_CRC_ERROR);

    /* 3. bruit avant la trame : resynchronisation */
    {
        uint8_t stream[64] = {0x00, 0x13, 0x55};
        frame_decoder_init(&d);
        n = frame_encode(9, pl, 3, stream + 3, sizeof stream - 3);
        assert(feed_all(&d, stream, n + 3) == FRAME_OK);
        assert(frame_id(&d) == 9);
    }

    /* 4. deux trames a la suite */
    {
        uint8_t stream[64];
        size_t n1, n2, ok = 0;
        frame_decoder_init(&d);
        n1 = frame_encode(1, pl, 3, stream, sizeof stream);
        n2 = frame_encode(2, pl, 2, stream + n1, sizeof stream - n1);
        for (size_t i = 0; i < n1 + n2; i++)
            if (frame_decoder_feed(&d, stream[i]) == FRAME_OK)
                ok++;
        assert(ok == 2);
    }

    /* 5. payload vide */
    frame_decoder_init(&d);
    n = frame_encode(5, NULL, 0, buf, sizeof buf);
    assert(n == 5);
    assert(feed_all(&d, buf, n) == FRAME_OK);
    assert(frame_len(&d) == 0);

    /* 6. refus des entrees invalides */
    assert(frame_encode(1, pl, FRAME_MAX_PAYLOAD + 1, buf, sizeof buf) == 0);
    assert(frame_encode(1, pl, 3, buf, 4) == 0);

    printf("frame: all tests passed\n");
    return 0;
}
