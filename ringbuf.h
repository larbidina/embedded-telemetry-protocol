
#ifndef RINGBUF_H

#define RINGBUF_H

#include <stdint.h>

#include <stddef.h>

#include <stdbool.h>

 

typedef struct {

    uint8_t *buf;

    size_t size;

    size_t head;

    size_t tail;

    size_t count;

} ringbuf_t;

 

void   ringbuf_init(ringbuf_t *rb, uint8_t *storage, size_t size);

bool   ringbuf_push(ringbuf_t *rb, uint8_t byte);

bool   ringbuf_pop(ringbuf_t *rb, uint8_t *byte);

size_t ringbuf_count(const ringbuf_t *rb);

 

#endif
