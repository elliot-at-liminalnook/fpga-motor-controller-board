// Two explicit short grants for this host simulation. The second can
// only keep the final position of a completed one-way arm movement.
// Session and sample counters continue uninterrupted. The second plan
// has a distinct expected key even while holding the identical position.
ALWAYS unsigned check_sample(const Mandate* p,const Reading* a,const PolicyState* m) {
    if(m->slot<p->length)return check_segment(p,a,m);
    if(!valid_mandate(p) || !p->cruise || p->cruise+40u>p->length ||
       p->length!=800u || p->hold<40u || p->hold>=800u || !p->continuation ||
       p->continuation==p->key || m->slot>=p->length+p->hold)return 1u;
    if(a->slot!=m->slot || a->expires<=a->slot ||
       a->expires>p->length+p->hold)return 4u;
    if(a->joint_id!=a->slot || a->hand_id!=a->slot+1u)return 8u;
    // Include the preceding sample as the time origin for local validity.
    // Slot zero in check_segment is exclusively the original start at rest.
    unsigned offset=p->length-1u;
    Reading v=*a;
    v.slot-=offset;
    v.expires-=offset;
    v.joint_id-=offset;
    v.hand_id-=offset;
    PolicyState memory=*m;
    memory.slot-=offset;
    Mandate stationary=*p;
    stationary.length=p->hold+1u;
    stationary.key=p->continuation;
    return check_segment(&stationary,&v,&memory);
}
