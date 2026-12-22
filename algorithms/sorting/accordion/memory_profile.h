/*
 * Accordion Sort
 * Copyright (c) 2026 Heikki Kullas
 *
 * SPDX-License-Identifier: MIT
 */

// AI-assisted tool for memory profiling.

#ifndef MEMORY_PROFILE_H
#define MEMORY_PROFILE_H

#include <stddef.h>
#include <stdlib.h>

#ifdef ACCORDION_MEMORY_PROFILE

typedef struct memory_stats {
    size_t malloc_calls;
    size_t realloc_calls;
    size_t free_calls;

    size_t allocated_bytes;
    size_t freed_bytes;

    size_t current_bytes;
    size_t peak_bytes;
} memory_stats_t;

void *profile_malloc(size_t size);
void *profile_realloc(void *ptr, size_t size);
void profile_free(void *ptr);

__declspec(dllexport) void memory_profile_reset(void);
__declspec(dllexport) memory_stats_t memory_profile_get_stats(void);

#define MEM_MALLOC(size) profile_malloc(size)
#define MEM_REALLOC(ptr, size) profile_realloc(ptr, size)
#define MEM_FREE(ptr) profile_free(ptr)

#else

#define MEM_MALLOC(size) malloc(size)
#define MEM_REALLOC(ptr, size) realloc(ptr, size)
#define MEM_FREE(ptr) free(ptr)

#endif

#endif
