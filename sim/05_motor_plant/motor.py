"""A permanent-magnet motor as a small set of equations: the "plant".

In control work the plant is the thing being controlled. Here it is the
motor. This file holds no controller and nothing about our board, so
later work can import it and put any controller or inverter around it.

The motor
---------
A surface permanent-magnet synchronous motor: magnets on the surface of
the rotor (the part that turns), three windings in the stator (the part
that stays still). "Synchronous" means the rotor turns exactly in step
with the currents.

The frame
---------
The three winding currents are sine waves while the motor turns, which
makes them awkward to control. Seen from the rotor they are two steady
numbers. That view is the rotor frame, or "dq" frame:

    d  (direct)      points along the rotor's magnets
    q  (quadrature)  points a quarter of an electrical turn ahead of d

Current along q makes torque. Current along d only adds to or takes from
the magnets' field, and in this kind of motor makes no torque.

Two conversions take three phase values to dq and back:

    Clarke  three phase values -> two values (alpha, beta) fixed to the stator
    Park    alpha, beta -> d, q, by turning through the rotor's angle

They are "amplitude-invariant": three sine waves that each peak at 30 A
become a dq current whose length is 30 A. Voltages are phase to neutral,
where neutral is the point inside the motor where the three windings
join.

The equations
-------------
    v_d = R i_d + L di_d/dt - w_e L i_q
    v_q = R i_q + L di_q/dt + w_e (L i_d + flux)
    torque = 1.5 * pole_pairs * flux * i_q
    J dw/dt = torque - load - friction * w
    w_e = pole_pairs * w
    d(angle)/dt = w

    v_d, v_q    voltage on the d and q axes, volts (phase amplitude)
    i_d, i_q    current on the d and q axes, amps (phase amplitude)
    R           resistance of one winding, phase to neutral, ohms
    L           inductance of one winding, phase to neutral, henries.
                A surface-magnet motor has the same L on d and on q.
    flux        flux linkage of the magnets, in webers (volt-seconds):
                how much of the magnets' field the windings catch. One
                number sets both the torque per amp and the volts per
                unit of speed.
    w           mechanical speed of the shaft, radians per second
    w_e         electrical speed. One mechanical turn passes pole_pairs
                pairs of magnets, so the currents go through pole_pairs
                cycles.
    pole_pairs  number of north-south magnet pairs on the rotor
    torque      turning force the motor makes, newton metres
    J           moment of inertia: how hard the rotor, and anything
                fixed to it, is to spin up, kg m^2
    load        torque taken by whatever the shaft drives, N m. A fixed
                number: positive opposes forward rotation. It does not
                change sign with direction.
    friction    drag that grows with speed, N m per rad/s
    angle       mechanical angle of the shaft, radians. The electrical
                angle is pole_pairs * angle, and zero means the magnets
                line up with winding A.

The term w_e * flux is the back-EMF: the voltage the spinning magnets
generate in the windings. It opposes the supply, and it is why a motor
has a top speed. The two terms with w_e * L are "cross-coupling": once
the motor turns, current on one axis makes a voltage on the other.

The 1.5 in the torque line comes with the amplitude-invariant
conversion: three windings, each carrying a sine wave, add up to one and
a half times one winding's peak.

What is left out is listed in README.md.
"""
import math

SQRT3 = math.sqrt(3.0)

# ODrive D5065 270KV. Every figure is from the table in
# docs/system-map.md (source: ODrive's documentation, read 2026-11-25).
# ODrive states that all figures are approximate.
D5065 = {
    "speed_constant_rpm_per_v": 270.0,  # voltage is line-to-line amplitude
    "torque_constant_nm_per_a": 0.031,  # current is phase amplitude
    "pole_pairs": 7,
    "resistance_ohm": 0.039,  # phase to neutral
    "inductance_h": 16e-6,  # phase to neutral
}


def flux_from_torque_constant(kt, pole_pairs):
    """Flux linkage (Wb) from a torque constant in N m per amp of phase amplitude.

    The torque line above says torque / i_q = 1.5 * pole_pairs * flux.
    """
    return kt / (1.5 * pole_pairs)


def flux_from_speed_constant(kv, pole_pairs):
    """Flux linkage (Wb) from a speed constant in RPM per volt of line-to-line amplitude.

    At kv RPM the motor generates 1 V between two wires. Phase to
    neutral that is 1 / sqrt(3) volts, and it equals w_e * flux.
    """
    w_e = kv * 2 * math.pi / 60 * pole_pairs  # electrical rad/s at 1 V
    return (1 / SQRT3) / w_e


def clarke(a, b, c):
    """Three phase values to alpha, beta (amplitude-invariant)."""
    return (2 * a - b - c) / 3, (b - c) / SQRT3


def inverse_clarke(alpha, beta):
    """Alpha, beta to three phase values that add up to zero."""
    return alpha, -alpha / 2 + SQRT3 / 2 * beta, -alpha / 2 - SQRT3 / 2 * beta


def park(alpha, beta, electrical_angle):
    """Alpha, beta to d, q: the same arrow seen from the turning rotor."""
    c, s = math.cos(electrical_angle), math.sin(electrical_angle)
    return alpha * c + beta * s, -alpha * s + beta * c


def inverse_park(d, q, electrical_angle):
    """d, q back to alpha, beta."""
    c, s = math.cos(electrical_angle), math.sin(electrical_angle)
    return d * c - q * s, d * s + q * c


def abc_to_dq(a, b, c, electrical_angle):
    """Three phase values to d, q (Clarke, then Park)."""
    return park(*clarke(a, b, c), electrical_angle)


def dq_to_abc(d, q, electrical_angle):
    """d, q to three phase values (inverse Park, then inverse Clarke)."""
    return inverse_clarke(*inverse_park(d, q, electrical_angle))


class Motor:
    """The equations in this file's docstring, stepped forward in time.

    State, readable and writable between steps:
        i_d, i_q  amps
        speed     mechanical, rad/s
        angle     mechanical, rad

    Set locked=True to clamp the shaft: speed stays zero and the angle
    stays where it is, whatever the torque.

    Each step uses the classical fourth-order Runge-Kutta method (RK4):
    it works out the slopes at four points inside the step and blends
    them. The step size is the caller's choice. It must be short next to
    L / R and next to one electrical cycle.
    """

    def __init__(self, resistance, inductance, flux, pole_pairs, inertia, friction=0.0, locked=False):
        self.resistance = resistance
        self.inductance = inductance
        self.flux = flux
        self.pole_pairs = pole_pairs
        self.inertia = inertia
        self.friction = friction
        self.locked = locked
        self.i_d = 0.0
        self.i_q = 0.0
        self.speed = 0.0
        self.angle = 0.0

    # ---- things worked out from the state
    @property
    def electrical_angle(self):
        return self.pole_pairs * self.angle

    @property
    def electrical_speed(self):
        return self.pole_pairs * self.speed

    @property
    def torque(self):
        return 1.5 * self.pole_pairs * self.flux * self.i_q

    @property
    def copper_loss(self):
        """Heat in the three windings, watts: 1.5 * I^2 * R."""
        return 1.5 * (self.i_d**2 + self.i_q**2) * self.resistance

    def phase_currents(self):
        """The three winding currents, amps."""
        return dq_to_abc(self.i_d, self.i_q, self.electrical_angle)

    # ---- stepping
    def step_dq(self, v_d, v_q, dt, load=0.0):
        """Advance by dt seconds with a voltage that is fixed in the rotor frame."""
        self._rk4(v_d, v_q, False, dt, load)

    def step_abc(self, v_a, v_b, v_c, dt, load=0.0):
        """Advance by dt seconds with three phase voltages held steady.

        This is what an inverter does. If the rotor turns during the
        step, the voltage it sees in its own frame turns the other way.
        Only the differences between the three voltages matter: adding
        the same amount to all three changes nothing.
        """
        alpha, beta = clarke(v_a, v_b, v_c)
        self._rk4(alpha, beta, True, dt, load)

    def _slopes(self, i_d, i_q, speed, angle, v1, v2, stator_frame, load):
        """Rates of change of the four state values: the equations, solved for the derivatives."""
        if stator_frame:
            v_d, v_q = park(v1, v2, self.pole_pairs * angle)
        else:
            v_d, v_q = v1, v2
        w_e = self.pole_pairs * speed
        R, L = self.resistance, self.inductance
        di_d = (v_d - R * i_d + w_e * L * i_q) / L
        di_q = (v_q - R * i_q - w_e * (L * i_d + self.flux)) / L
        if self.locked:
            return di_d, di_q, 0.0, 0.0
        torque = 1.5 * self.pole_pairs * self.flux * i_q
        d_speed = (torque - load - self.friction * speed) / self.inertia
        return di_d, di_q, d_speed, speed

    def _rk4(self, v1, v2, stator_frame, dt, load):
        if self.locked:
            self.speed = 0.0
        y = (self.i_d, self.i_q, self.speed, self.angle)
        f = self._slopes
        k1 = f(*y, v1, v2, stator_frame, load)
        k2 = f(*(a + 0.5 * dt * k for a, k in zip(y, k1)), v1, v2, stator_frame, load)
        k3 = f(*(a + 0.5 * dt * k for a, k in zip(y, k2)), v1, v2, stator_frame, load)
        k4 = f(*(a + dt * k for a, k in zip(y, k3)), v1, v2, stator_frame, load)
        self.i_d, self.i_q, self.speed, self.angle = (
            a + dt / 6 * (p + 2 * q + 2 * r + s) for a, p, q, r, s in zip(y, k1, k2, k3, k4)
        )
