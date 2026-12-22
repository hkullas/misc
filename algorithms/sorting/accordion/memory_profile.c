/*
 * Accordion Sort
 * Copyright (c) 2026 Heikki Kullas
 *
 * SPDX-License-Identifier: MIT
 */

// AI-assisted tool for memory profiling.

#include "memory_profile.h"

#ifdef ACCORDION_MEMORY_PROFILE

#include <stdint.h>

typedef union memory_header {
    size_t size;
    max_align_t alignment;
} memory_header_t;

static memory_stats_t stats = {0};

static void track_allocation(size_t size) {
    stats.allocated_bytes += size;
    stats.current_bytes += size;

    if (stats.current_bytes > stats.peak_bytes) {
        stats.peak_bytes = stats.current_bytes;
    }
}

static void track_release(size_t size) {
    stats.freed_bytes += size;
    stats.current_bytes -= size;
}

void *profile_malloc(size_t size) {
    stats.malloc_calls++;

    if (size > SIZE_MAX - sizeof(memory_header_t)) {
        return NULL;
    }

    memory_header_t *header = malloc(sizeof(*header) + size);

    if (!header) {
        return NULL;
    }

    header->size = size;
    track_allocation(size);

    return header + 1;
}

void *profile_realloc(void *ptr, size_t size) {
    stats.realloc_calls++;

    if (!ptr) {
        if (size > SIZE_MAX - sizeof(memory_header_t)) {
            return NULL;
        }

        memory_header_t *header = malloc(sizeof(*header) + size);

        if (!header) {
            return NULL;
        }

        header->size = size;
        track_allocation(size);

        return header + 1;
    }

    memory_header_t *header = (memory_header_t *)ptr - 1;
    size_t old_size = header->size;

    if (!size) {
        track_release(old_size);
        free(header);
        return NULL;
    }

    if (size > SIZE_MAX - sizeof(memory_header_t)) {
        return NULL;
    }

    memory_header_t *updated = realloc(header, sizeof(*header) + size);

    if (!updated) {
        return NULL;
    }

    updated->size = size;

    track_release(old_size);
    track_allocation(size);

    return updated + 1;
}

void profile_free(void *ptr) {
    stats.free_calls++;

    if (!ptr) {
        return;
    }

    memory_header_t *header = (memory_header_t *)ptr - 1;

    track_release(header->size);
    free(header);
}

void memory_profile_reset(void) {
    if (!stats.current_bytes) {
        stats = (memory_stats_t){0};
    }
}

memory_stats_t memory_profile_get_stats(void) {
    return stats;
}

#endif
