    // Keep each pulse train's missing fraction for the next frame.
    // A new driver instance starts with zero residue. Never feed a damaged
    // or non-finite residue to the floating point to unsigned conversion.
    for (unsigned j = 0; j < 3; ++j) {
        if (!(__builtin_fabsf(h->fraction[j]) <= .5f)) {
            out->pulse[0] = out->pulse[1] = out->pulse[2] = 0;
            h->fault |= 128u;
            out->stop = h->fault;
            return;
        }
    }
    const unsigned low = (2u*s->half + 24u) / 25u;
    const unsigned high = s->half - low;
    for (unsigned j = 0; j < 3; ++j) {
        float pwm = j == 0 ? out->vu : j == 1 ? out->vv : out->vw;
        float total = pwm * s->half + h->fraction[j];
        // Allow single-precision roundoff at either end of the 8% margin.
        if (!(pwm >= .079999f && pwm <= .920001f && total >= 0.f && total <= (float)s->half)) {
            out->pulse[0] = out->pulse[1] = out->pulse[2] = 0;
            h->fault |= 128u;
            out->stop = h->fault;
            return;
        }
        unsigned nearest = (unsigned)(total + .5f);
        unsigned guarded = nearest > high ? high : nearest < low ? low : nearest;
        out->pulse[j] = guarded;
        // Clear at hard limits so an unrealizable pulse cannot wind up.
        h->fraction[j] = guarded == nearest ? total - (float)nearest : 0.f;
    }
