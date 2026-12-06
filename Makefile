.RECIPEPREFIX = >
CC = gcc
CFLAGS = -Wall -Wextra -std=c11
TESTS = test_crc test_ringbuf test_frame

.PHONY: all test clean

all: $(TESTS)

test_crc: test_crc.c crc16.c
> $(CC) $(CFLAGS) -o $@ $^

test_ringbuf: test_ringbuf.c ringbuf.c
> $(CC) $(CFLAGS) -o $@ $^

test_frame: test_frame.c frame.c crc16.c
> $(CC) $(CFLAGS) -o $@ $^

test: all
> ./test_crc.exe
> ./test_ringbuf.exe
> ./test_frame.exe

clean:
> rm -f $(TESTS) *.exe
