/* The grid search of negotiate.py, in C for speed. Same rules as Negotiator.search in Python:
 * 8 directions; a bend of 45 degrees costs turn[1], 90 degrees turn[2], sharper is not allowed; a step costs its
 * length (1 or sqrt 2) x price of the cell entered; a layer change costs via_price at that cell; the estimate of
 * what is left is ahead[cell], which never overstates. One state per (layer, cell), remembering the direction it
 * was entered from, as boardlib.Router._fast_walk does.
 *
 * Built by negotiate.py with:  gcc -O2 -shared -fPIC -o astar.so astar.c -lm
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct { double f, g; int32_t s; } item;

static void push(item *heap, int *n, item it) {
    int i = (*n)++;
    while (i > 0) {
        int p = (i - 1) / 2;
        if (heap[p].f <= it.f) break;
        heap[i] = heap[p];
        i = p;
    }
    heap[i] = it;
}

static item pop(item *heap, int *n) {
    item top = heap[0], last = heap[--(*n)];
    int i = 0;
    for (;;) {
        int c = 2 * i + 1;
        if (c >= *n) break;
        if (c + 1 < *n && heap[c + 1].f < heap[c].f) c++;
        if (heap[c].f >= last.f) break;
        heap[i] = heap[c];
        i = c;
    }
    heap[i] = last;
    return top;
}

/* Returns the path length written to out (pairs of layer, cell, start first), or -1 if no goal is reachable,
 * or -2 if out is too small. */
int astar(int nl, int w, int h, const uint8_t *blocked, const double *price, const double *via_price,
          const uint8_t *goal, const double *ahead, const int32_t *sources, int nsrc, const double *turn,
          int32_t *out, int maxlen)
{
    const int size = w * h, total = nl * size;
    static const int dx[8] = {1, 1, 0, -1, -1, -1, 0, 1};
    static const int dy[8] = {0, 1, 1, 1, 0, -1, -1, -1};
    const double len[8] = {1.0, M_SQRT2, 1.0, M_SQRT2, 1.0, M_SQRT2, 1.0, M_SQRT2};
    double *best = malloc(sizeof(double) * total);
    int32_t *came = malloc(sizeof(int32_t) * total);
    int8_t *facing = malloc(total);
    /* room for every source from the start: a terminal can be thousands of cells (a copper area), and pushing past
     * the end of the heap corrupted memory (seen as "realloc(): invalid next size", 2026-11-27) */
    int cap = (1 << 16) > 2 * nsrc + 16 ? (1 << 16) : 2 * nsrc + 16, n = 0;
    item *heap = malloc(sizeof(item) * cap);
    int end = -1, result = -1;
    if (!best || !came || !facing || !heap) { result = -3; goto done; }
    for (int i = 0; i < total; i++) { best[i] = INFINITY; came[i] = -1; facing[i] = 8; }
    for (int i = 0; i < nsrc; i++) {
        int k = sources[2 * i], q = sources[2 * i + 1], s = k * size + q;
        if (best[s] > 0) { best[s] = 0; item it = {ahead[q], 0, s}; push(heap, &n, it); }
    }
    while (n) {
        item it = pop(heap, &n);
        int s = it.s;
        if (it.g > best[s]) continue;
        if (goal[s]) { end = s; break; }
        int k = s / size, q = s % size, x = q % w, y = q / w, d = facing[s];
        for (int nd = 0; nd < 8; nd++) {
            int turn_steps = 0;
            if (d < 8) {
                turn_steps = (nd - d + 8) % 8;
                if (turn_steps > 4) turn_steps = 8 - turn_steps;
                if (turn_steps > 2) continue;
            }
            int jx = x + dx[nd], jy = y + dy[nd];
            if (jx < 0 || jy < 0 || jx >= w || jy >= h) continue;
            int t = k * size + jy * w + jx;
            if (blocked[t] && !goal[t]) continue;
            double g = it.g + len[nd] * price[t] + turn[turn_steps];
            if (g < best[t]) {
                best[t] = g; came[t] = s; facing[t] = (int8_t)nd;
                if (n == cap) { cap *= 2; item *bigger = realloc(heap, sizeof(item) * cap); if (!bigger) { result = -3; goto done; } heap = bigger; }
                item nx = {g + ahead[jy * w + jx], g, t};
                push(heap, &n, nx);
            }
        }
        double vp = via_price[q];
        if (isfinite(vp)) {
            for (int m = 0; m < nl; m++) {
                if (m == k) continue;
                int t = m * size + q;
                if (blocked[t]) continue;
                double g = it.g + vp;
                if (g < best[t]) {
                    best[t] = g; came[t] = s; facing[t] = 8;
                    if (n == cap) { cap *= 2; item *bigger = realloc(heap, sizeof(item) * cap); if (!bigger) { result = -3; goto done; } heap = bigger; }
                    item nx = {g + ahead[q], g, t};
                    push(heap, &n, nx);
                }
            }
        }
    }
    if (end >= 0) {
        int count = 0;
        for (int s = end; s >= 0; s = came[s]) count++;
        if (count > maxlen) { result = -2; goto done; }
        int i = count;
        for (int s = end; s >= 0; s = came[s]) { i--; out[2 * i] = s / size; out[2 * i + 1] = s % size; }
        result = count;
    }
done:
    free(best); free(came); free(facing); free(heap);
    return result;
}
