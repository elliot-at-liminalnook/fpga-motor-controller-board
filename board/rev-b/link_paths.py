"""Carry part of the long positive feed on the back of the board."""
from design import P
from layout import BOT,MID,rect


def plane(b):
    # Keep clear of D2's switch node. The gap to the adjacent U and V
    # sensing lines also limits how much copper follows their edges.
    b.zone(P,MID,rect(27,40,53,202),2,.65,.6)
    b.zone(P,BOT,[(34,.6),(293.4,.6),(293.4,69.5),(53.5,69.5),(53.5,172.5),
                  (293.4,172.5),(293.4,241.4),(34,241.4),(34,172.5),(29,172.5),
                  (29,69.5),(34,69.5)],2,.65,.6)


def transfer(b):
    # Enter and leave the back of each bay on both sides of the two
    # long traces crossing the outer pour. Rotate the opposite row.
    for i in range(3):
        for x,y in [(67,8),(67,16),(67,24),(67,32),(65,41),(65,52),
                    (82,14),(80,21),(80,27),(78,33),(85,55),(85,63)]:
            b.via(P,x+76*i,y)
            b.via(P,348-x-76*i,242-y)
    for x in (41,59):
        for y in (217,221,225,229,233):
            b.via(P,x,y)


def brake(b):
    # Go around D2's negative pole at the board edge. Tie the pour to
    # the inner link locally instead of using a single bias supply via.
    b.zone(P,[BOT,MID],[(8.4,229),(19.5,229),(19.5,236.7),
                        (50.5,236.7),(50.5,241.4),(8.4,241.4)],3,.65,.6)
    for y in (219,223,227,231,235):
        b.via(P,38.5,y)


def reinforce(b):
    plane(b)
    transfer(b)
    brake(b)
    # Share the end of the short transfer near the motor post.
    for i in range(3):
        for x,y in [(85,12),(84,18)]:
            b.via(P,x+76*i,y)
            b.via(P,348-x-76*i,242-y)
