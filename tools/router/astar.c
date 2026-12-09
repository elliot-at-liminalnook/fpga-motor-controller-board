/* The grid search of negotiate.py, in C for speed. Same rules as Negotiator.search in Python:
 * 8 directions; a bend of 45 degrees costs turn[1], 90 degrees turn[2], sharper is not allowed; a step costs its
 * length (1 or sqrt 2) x price of the cell entered; a layer change costs the via price at that cell; the estimate of
 * what is left is ahead[cell], which never overstates. One state per (layer, cell), remembering the direction it
 * was entered from, as boardlib.Router._fast_walk does.
 *
 * Since 2026-12-09 the price of a cell is worked out here, when the search first reaches the cell, from the router's
 * own whole-board maps. Before, numpy worked out the price of every cell of the search's window before every search,
 * most of which the search never visited.
 *
 *   price of a track cell = (1 + hist x history) x (1 + present x other nets' space there) x penalty x layer cost
 *                           [x extra, a map of this net's own, if given]
 *                           x (1 + hug) unless the cell touches space a track may not use (see track_price)
 *                           x (1 + noise) where field, a map of the copper this net should keep away from, is set
 *   price of a via        = (1 + hist x mean history over the layers) x (1 + present x other nets' via space there,
 *                           summed over the layers) x via_cost, where a via may stand at all
 *
 * The maps (ok_t, history, penalty, occ_t, occ_v, extra: nl x ny x nx; ok_v: ny x nx) cover the whole board; the
 * search works in the window of w x h cells whose corner is (i0, j0). goal and ahead cover the window only.
 *
 * Built by negotiate.py with:  gcc -O2 -shared -fPIC -o astar.so astar.c -lm
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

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

typedef struct {
    int nl, nx, ny, i0, j0, w, h;
    const uint8_t *ok_t, *ok_v, *ok_w;
    const float *history, *penalty, *extra;
    const int16_t *occ_t, *occ_v, *field;
    const double *layer_cost;
    double present, hist, via_cost, hug, noise, neck;
} maps;

/* where cell q of the window (on layer k) lies in a whole-board map */
static inline long at(const maps *m, int k, int q) {
    return ((long)k * m->ny + (m->j0 + q / m->w)) * m->nx + (m->i0 + q % m->w);
}

static inline double track_price(const maps *m, int k, int q) {
    long a = at(m, k, q);
    double p = (1.0 + m->hist * (double)m->history[a]) * (1.0 + m->present * (double)m->occ_t[a]);
    p = p * (double)m->penalty[a] * m->layer_cost[k];
    if (m->extra) p *= (double)m->extra[a];
    if (m->field && m->field[a]) p *= 1.0 + m->noise;
    /* a wide net where only its narrowest width fits (ok_w: where the full width does): it may pass, at a price */
    if (m->ok_w && !m->ok_w[a]) p *= m->neck;
    if (m->hug > 0) {
        /* A cell with open board on every side costs a little more than one that touches fixed copper's keep-out or
         * another net's space: so a track runs along what is already there and leaves the open board in one piece,
         * as a person lays a bus, instead of down the middle of a gap that then takes nothing else (2026-12-09). */
        int x = m->i0 + q % m->w, y = m->j0 + q / m->w, open = 1;
        if (x < 1 || y < 1 || x > m->nx - 2 || y > m->ny - 2) open = 0;
        else {
            static const int ox[8] = {1, 1, 0, -1, -1, -1, 0, 1}, oy[8] = {0, 1, 1, 1, 0, -1, -1, -1};
            for (int i = 0; i < 8 && open; i++) {
                long b = a + oy[i] * (long)m->nx + ox[i];
                if (!m->ok_t[b] || m->occ_t[b]) open = 0;
            }
        }
        if (open) p *= 1.0 + m->hug;
    }
    return p;
}

static inline double via_price(const maps *m, int q) {
    long a = at(m, 0, q), layer = (long)m->ny * m->nx;
    if (!m->ok_v[a]) return INFINITY;
    float h = 0;
    long shared = 0;
    for (int k = 0; k < m->nl; k++) { h += m->history[a + k * layer]; shared += m->occ_v[a + k * layer]; }
    return (1.0 + m->hist * (double)(h / m->nl)) * (1.0 + m->present * (double)shared) * m->via_cost;
}

/* Returns the path length written to out (pairs of layer, window cell, start first), or -1 if no goal is reachable,
 * -2 if out is too small, -3 if memory ran out. *steps receives the number of states taken off the heap.
 *
 * exact = 0: one state a cell. The direction a cell was best reached from is remembered and the bend's price taken
 * from that, which is quick and nearly right: a cheaper way with one bend fewer can be missed.
 * exact = 1 (2026-12-09): a state is a cell AND the direction it was entered from (9 a cell: 8 directions, and
 * "none" for a start or a via). Bends are then priced exactly, at 9 times the memory. Used for the tidying at the
 * end of a run, where a step of one grid point left at a wall's tip was found (cases.py, corner_no_right_angle).
 *
 * plane (2026-12-09), or NULL: a whole-board map, 1 where a via lands on a plane of this net on an inner layer.
 * A via there ends the search: the plane is copper the net already has. The path's last entry then has layer nl. */
int route_search(int nl, int nx, int ny, int i0, int j0, int w, int h,
                 const uint8_t *ok_t, const uint8_t *ok_v, const float *history, const float *penalty, const float *extra,
                 const int16_t *occ_t, const int16_t *occ_v, const int16_t *field, const double *layer_cost,
                 double present, double hist, double via_cost, double hug, double noise,
                 const uint8_t *ok_w, double neck, int exact, const uint8_t *plane, double plane_part,
                 const uint8_t *goal, const double *ahead, const int32_t *sources, int nsrc, const double *turn,
                 int32_t *out, int maxlen, long *steps)
{
    const maps m = {nl, nx, ny, i0, j0, w, h, ok_t, ok_v, ok_w, history, penalty, extra, occ_t, occ_v, field, layer_cost,
                    present, hist, via_cost, hug, noise, neck};
    const int size = w * h, cells = nl * size, D = exact ? 9 : 1;
    const long total = (long)(cells + (plane ? size : 0)) * D;
    static const int dx[8] = {1, 1, 0, -1, -1, -1, 0, 1};
    static const int dy[8] = {0, 1, 1, 1, 0, -1, -1, -1};
    const double len[8] = {1.0, M_SQRT2, 1.0, M_SQRT2, 1.0, M_SQRT2, 1.0, M_SQRT2};
    double *best = malloc(sizeof(double) * total);
    int32_t *came = malloc(sizeof(int32_t) * total);
    int8_t *facing = malloc(cells + size);
    /* room for every source from the start: a terminal can be thousands of cells (a copper area), and pushing past
     * the end of the heap corrupted memory (seen as "realloc(): invalid next size", 2026-11-27) */
    int cap = (1 << 16) > 2 * nsrc + 16 ? (1 << 16) : 2 * nsrc + 16, n = 0;
    item *heap = malloc(sizeof(item) * cap);
    long end = -1;
    int result = -1;
    long taken = 0;
    if (!best || !came || !facing || !heap || total > 2000000000L) { result = -3; goto done; }
    for (long i = 0; i < total; i++) best[i] = INFINITY;
    memset(came, 0xff, sizeof(int32_t) * total);            /* -1 everywhere */
    memset(facing, 8, cells + size);
    for (int i = 0; i < nsrc; i++) {
        int k = sources[2 * i], q = sources[2 * i + 1];
        int s = (k * size + q) * D + (exact ? 8 : 0);
        if (best[s] > 0) { best[s] = 0; item it = {ahead[q], 0, s}; push(heap, &n, it); }
    }
    while (n) {
        item it = pop(heap, &n);
        int s = it.s, c = s / D;
        if (it.g > best[s]) continue;
        taken++;
        if (c >= cells || goal[c]) { end = s; break; }
        int k = c / size, q = c % size, x = q % w, y = q / w, d = exact ? s % D : facing[c];
        for (int nd = 0; nd < 8; nd++) {
            int turn_steps = 0;
            if (d < 8) {
                turn_steps = (nd - d + 8) % 8;
                if (turn_steps > 4) turn_steps = 8 - turn_steps;
                if (turn_steps > 2) continue;
            }
            int jx = x + dx[nd], jy = y + dy[nd];
            if (jx < 0 || jy < 0 || jx >= w || jy >= h) continue;
            int tq = jy * w + jx, tc = k * size + tq, t = tc * D + (exact ? nd : 0);
            if (!ok_t[at(&m, k, tq)] && !goal[tc]) continue;
            double g = it.g + len[nd] * track_price(&m, k, tq) + turn[turn_steps];
            if (g < best[t]) {
                best[t] = g; came[t] = s;
                if (!exact) facing[tc] = (int8_t)nd;
                if (n == cap) { cap *= 2; item *bigger = realloc(heap, sizeof(item) * cap); if (!bigger) { result = -3; goto done; } heap = bigger; }
                item next = {g + ahead[tq], g, t};
                push(heap, &n, next);
            }
        }
        double vp = via_price(&m, q);
        if (isfinite(vp) && plane && plane[at(&m, 0, q)]) {
            int t = (cells + q) * D;
            double g = it.g + vp * plane_part;       /* a via down to the net's own plane: priced at a part of a via */
            if (g < best[t]) {
                best[t] = g; came[t] = s;
                if (n == cap) { cap *= 2; item *bigger = realloc(heap, sizeof(item) * cap); if (!bigger) { result = -3; goto done; } heap = bigger; }
                item next = {g, g, t};
                push(heap, &n, next);
            }
        }
        if (isfinite(vp)) {
            for (int l = 0; l < nl; l++) {
                if (l == k) continue;
                int tc = l * size + q, t = tc * D + (exact ? 8 : 0);
                if (!ok_t[at(&m, l, q)]) continue;
                double g = it.g + vp;
                if (g < best[t]) {
                    best[t] = g; came[t] = s;
                    if (!exact) facing[tc] = 8;
                    if (n == cap) { cap *= 2; item *bigger = realloc(heap, sizeof(item) * cap); if (!bigger) { result = -3; goto done; } heap = bigger; }
                    item next = {g + ahead[q], g, t};
                    push(heap, &n, next);
                }
            }
        }
    }
    if (end >= 0) {
        int count = 0;
        for (long s = end; s >= 0; s = came[s]) count++;
        if (count > maxlen) { result = -2; goto done; }
        int i = count;
        for (long s = end; s >= 0; s = came[s]) { i--; out[2 * i] = (int)((s / D) / size); out[2 * i + 1] = (int)((s / D) % size); }
        result = count;
    }
done:
    if (steps) *steps = taken;
    free(best); free(came); free(facing); free(heap);
    return result;
}

/* Every cell within the given offsets of any of n cells, set to 1 in a mask of w x h (a net's "halo": the shape of a
 * disc pressed onto every cell of its centre line). cells are (x, y) pairs inside the mask's own frame. */
void stamp(uint8_t *mask, int w, int h, const int32_t *cells, int n, const int32_t *offsets, int noff)
{
    for (int i = 0; i < n; i++) {
        int x = cells[2 * i], y = cells[2 * i + 1];
        for (int o = 0; o < noff; o++) {
            int jx = x + offsets[2 * o], jy = y + offsets[2 * o + 1];
            if (jx >= 0 && jy >= 0 && jx < w && jy < h) mask[jy * w + jx] = 1;
        }
    }
}
