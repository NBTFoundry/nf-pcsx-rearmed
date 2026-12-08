// SPDX-License-Identifier: GPL-2.0-or-later
#include <assert.h>
#include "libpcsxcore/psxmem.h"

int main(void)
{
    assert(psxMemInit() == 0);
    psxCpu = &psxInt;

    // Check both the value and the surrounding bytes in the real core's RAM.
    psxMemWrite32(&psxRegs, 0, 0xaabbccdd);
    psxMemWrite16(&psxRegs, 1, 0x1234);
    assert(psxMemRead32(&psxRegs, 0) == 0xaa1234dd);
    assert(psxMemRead16(&psxRegs, 1) == 0x1234);

    psxMemWrite32(&psxRegs, 4, 0x55667788);
    psxMemWrite32(&psxRegs, 3, 0x12345678);
    assert(psxMemRead32(&psxRegs, 0) == 0x781234dd);
    assert(psxMemRead32(&psxRegs, 4) == 0x55123456);
    assert(psxMemRead32(&psxRegs, 3) == 0x12345678);

    // The byte after the end of physical RAM is the first byte of its mirror.
    psxMemWrite16(&psxRegs, 0x1fffff, 0xabcd);
    assert(psxMemRead8(&psxRegs, 0x1fffff) == 0xcd);
    assert(psxMemRead8(&psxRegs, 0) == 0xab);
    assert(psxMemRead16(&psxRegs, 0x1fffff) == 0xabcd);

    psxMemShutdown();
    return 0;
}
