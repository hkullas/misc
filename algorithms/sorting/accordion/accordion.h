/*
 * Accordion Sort
 * Copyright (c) 2026 Heikki Kullas
 *
 * SPDX-License-Identifier: MIT
 */

#ifndef ACCORDION_H
#define ACCORDION_H

#include <stdbool.h>
#include <stddef.h>

__declspec(dllexport)
int accordion_sort(int *array, size_t length, bool reverse);

#endif
