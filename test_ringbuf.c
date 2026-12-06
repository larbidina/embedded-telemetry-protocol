
#include <stdio.h>

#include <assert.h>

#include "ringbuf.h"

 

int main(void)

{

    uint8_t storage[4];

    ringbuf_t rb;

    uint8_t x;

 

    ringbuf_init(&rb, storage, sizeof storage);

 

    /* remplissage et debordement */

    for (uint8_t i = 1; i <= 4; i++)

        assert(ringbuf_push(&rb, i));

    assert(!ringbuf_push(&rb, 5));

 

    /* ordre FIFO */

    for (uint8_t i = 1; i <= 4; i++) {

        assert(ringbuf_pop(&rb, &x));

        assert(x == i);

    }

    assert(!ringbuf_pop(&rb, &x));

 

    /* bouclage des indices */

    assert(ringbuf_push(&rb, 1));

    assert(ringbuf_push(&rb, 2));

    assert(ringbuf_push(&rb, 3));

    assert(ringbuf_pop(&rb, &x) && x == 1);

    assert(ringbuf_push(&rb, 4));

    assert(ringbuf_push(&rb, 5));

    assert(!ringbuf_push(&rb, 6));

    assert(ringbuf_count(&rb) == 4);

 

    for (uint8_t i = 2; i <= 5; i++) {

        assert(ringbuf_pop(&rb, &x));

        assert(x == i);

 

 

    }

    assert(!ringbuf_pop(&rb, &x));

 

    printf("ringbuf: all tests passed\n");

    return 0;

}
