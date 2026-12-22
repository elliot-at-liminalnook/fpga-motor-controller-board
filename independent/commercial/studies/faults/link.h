/* What a drive's bus reply carries to the supervisor. SPDX-License-Identifier: MIT */
#ifndef FAULTS_LINK_H
#define FAULTS_LINK_H
typedef struct { unsigned long count; int fault; double iq, id; } link_t;   /* count: advanced by the control interrupt. Stock moteus has no such register */
#endif
