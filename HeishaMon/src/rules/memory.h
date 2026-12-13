#pragma once

#include <stdlib.h>
#include "../common/mem.h"

#undef OUT_OF_MEMORY
#define OUT_OF_MEMORY do { abort(); } while(0);
