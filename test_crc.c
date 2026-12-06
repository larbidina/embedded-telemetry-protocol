
#include <stdio.h>

#include <string.h>

#include "crc16.h"

 

int main(void)

{

    const char *msg = "123456789";

    uint16_t crc = crc16_ccitt((const uint8_t *)msg, strlen(msg));

    printf("CRC = 0x%04X (attendu 0x29B1)\n", crc);

    return (crc == 0x29B1) ? 0 : 1;

}
