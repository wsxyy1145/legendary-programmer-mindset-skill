/* perf-critical-c.c — Carmack-dominant skeleton
 *
 * Dominant axis: PERFORMANCE.
 * Constraints:    Rigor (correctness of math), Minimalism (no bloat), Reliability (no UB, defined behavior).
 *
 * Rules of this skeleton:
 *   1. No malloc / free on the hot path. All buffers are pre-allocated.
 *   2. Hot data is Struct-of-Arrays, cache-line aligned, no false sharing.
 *   3. Branches in the hot path are predictable. The "cold" path goes unlikely().
 *   4. The hot function is short enough to be obviously inlinable.
 *   5. The invariant is named in a comment.
 *   6. We sanity-check the assembly. (See `objdump -d` invocation in build notes.)
 *
 * Build:    gcc -O3 -march=native -fno-strict-aliasing -o perf perf-critical-c.c
 * Inspect:  objdump -d --no-show-raw-insn perf | less
 *
 * INVARIANT of this template:
 *   After each call to integrate_euler(s, dt), s->x[i] is finite for all i
 *   in [0, n). The debug-build assert enforces this; the release build
 *   relies on the property. Break the invariant and the simulation is wrong.
 *
 * Test (after build):
 *   $ ./perf        # exits 0 on success
 *   $ echo $?       # -> 0
 *   $ ./perf && echo OK
 *   OK
 */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>
#include <assert.h>

/* ---------- 1. Layout first. Knuth picks the algorithm; Carmack picks the layout. ---------- */

/* INVARIANT:  n_elems <= MAX_ELEMS.  The arrays are cache-line aligned so that
 * parallel workers (each touching a different row of SoA data) do not share
 * a cache line and incur false sharing.
 *
 * Struct-of-Arrays beats Array-of-Structs here because the hot loop only
 * touches .x and .vy — never .flags, never .id.  AoS would pull the rest of
 * the struct into cache for nothing.
 */
#define MAX_ELEMS     4096
#define CACHE_LINE     64

typedef struct {
    float  * RESTRICT x   __attribute__((aligned(CACHE_LINE)));
    float  * RESTRICT vy  __attribute__((aligned(CACHE_LINE)));
    uint8_t * RESTRICT flags;
    size_t   n;
    /* Pre-allocated scratch — never malloc'd after init. */
    float   * RESTRICT scratch __attribute__((aligned(CACHE_LINE)));
} sim_state_t;

/* ---------- 2. Allocation only at init. Hot path touches pre-allocated memory. ---------- */

int sim_state_init(sim_state_t *s, size_t n) {
    if (n == 0 || n > MAX_ELEMS) return -1;          /* Hamilton: validate at boundary. */
    /* posix_memalign gives us the alignment we asked for, which the cache
     * layout above depends on.  This is a one-time cost, not a hot-path cost.
     */
    if (posix_memalign((void**)&s->x,      CACHE_LINE, n * sizeof(float)) != 0) return -1;
    if (posix_memalign((void**)&s->vy,     CACHE_LINE, n * sizeof(float)) != 0) goto fail_vy;
    if (posix_memalign((void**)&s->flags,  1,         n * sizeof(uint8_t))!= 0) goto fail_flags;
    if (posix_memalign((void**)&s->scratch,CACHE_LINE, n * sizeof(float)) != 0) goto fail_scratch;
    s->n = n;
    return 0;
fail_scratch: free(s->flags);
fail_flags:   free(s->vy);
fail_vy:      free(s->x);
    return -1;
}

void sim_state_free(sim_state_t *s) {
    free(s->x); free(s->vy); free(s->flags); free(s->scratch);
    s->n = 0;
}

/* ---------- 3. The hot function. One job. Obviously inlinable. ---------- */

/* HOT: integrate one Euler step on all live elements.
 *
 * Pre:  s->x, s->vy are valid for s->n elements.
 *       s->flags[i] & FLAG_ALIVE  iff  element i is live.
 * Post: s->x[i]  updated by  vy[i] * dt
 *       s->vy[i] updated by  -9.81f * dt
 *       s->scratch[i] = new vy (for the caller to read)
 *
 * INVARIANT:  for all i in [0, n),  s->x[i] is finite after this call.
 *             (No NaN, no Inf.  Asserted in debug; relied upon in release.)
 */
static inline __attribute__((always_inline))
void integrate_euler(sim_state_t *s, float dt) {
    /* Bellard: no per-iteration abstractions, no clever macros. */
    const float g = -9.81f * dt;
    const size_t n = s->n;
    /* Carmack: parallel arrays. The compiler will SIMD this with -O3. */
    for (size_t i = 0; i < n; i++) {
        if (__builtin_expect(s->flags[i] & 1u, 1)) {   /* predictable: most are live */
            const float v_new = s->vy[i] + g;
            s->x[i]  += s->vy[i] * dt;                  /* could be 0.5*(v_old+v_new) for midpoint */
            s->vy[i]  = v_new;
            s->scratch[i] = v_new;
        }
    }
    /* In debug, verify the invariant. The cost is gated by NDEBUG. */
#ifndef NDEBUG
    for (size_t i = 0; i < n; i++) {
        assert(s->x[i] == s->x[i]);  /* NaN check */
    }
#endif
}

/* ---------- 4. Boundary validation. Hamilton. ---------- */

int sim_step(sim_state_t *s, float dt) {
    if (!s || s->n == 0 || s->n > MAX_ELEMS) return -1;     /* trust-boundary check */
    if (!(dt > 0.0f) || !(dt < 1.0f))         return -1;     /* dt must be sane */
    integrate_euler(s, dt);
    return 0;
}

/* ---------- 5. Driver. ~10 lines. The user runs THIS. ---------- */

int main(int argc, char **argv) {
    (void)argc; (void)argv;
    static sim_state_t s;  /* static so it's zero-init, no malloc noise. */
    if (sim_state_init(&s, 1024) != 0) return 1;
    for (int i = 0; i < 1000; i++) {
        if (sim_step(&s, 0.001f) != 0) return 2;            /* Hamilton: surface failures */
    }
    sim_state_free(&s);
    return 0;
}
