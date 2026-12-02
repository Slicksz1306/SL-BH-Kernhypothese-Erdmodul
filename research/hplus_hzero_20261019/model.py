"""Conditional 4D Schwarzschild balance benchmarks, not Earth capture physics.

SI constants: CODATA 2022; f is a declared sensitivity parameter, NOT fitted data.
No network, installation, file writes or calculations at import time beyond constants.
"""
from dataclasses import dataclass
import math

C = 299792458.0
G = 6.67430e-11
G_STD = 0.00015e-11
H = 6.62607015e-34
HBAR = H / (2 * math.pi)
KB = 1.380649e-23
EV = 1.602176634e-19
YEAR = 365.25 * 86400
MP = math.sqrt(HBAR * C / G)
LP = math.sqrt(HBAR * G / C**3)
A_BB = HBAR * C**6 / (15360 * math.pi * G**2)  # W kg^2
ALPHA_BB = A_BB / C**2  # kg^3/s
MIN_MASS = 1e6 * MP  # conservative numerical guard, not a proven physical boundary


def positive(value, name):
    if isinstance(value, bool) or not math.isfinite(value) or value <= 0:
        raise ValueError(f'{name} must be finite and positive')
    return value


def admissible_mass(mass):
    positive(mass, 'mass')
    if mass < MIN_MASS:
        raise ValueError('UNDEFINED: outside declared semiclassical reference domain')
    return mass


def scales(mass):
    """Geometric scales; do not interpret BB power as the Standard Model rate."""
    admissible_mass(mass)
    temp = HBAR * C**3 / (8 * math.pi * G * mass * KB)
    return {'mass_kg': mass, 'rs_m': 2 * G * mass / C**2,
            'temperature_K': temp, 'kT_MeV': KB * temp / (1e6 * EV),
            'power_BB_W': A_BB / mass**2, 'loss_BB_kg_s': ALPHA_BB / mass**2,
            'mass_over_planck': mass / MP}


def time_to_fraction(mass, fraction, f):
    """Only the constant-f vacuum reference, ending above the domain cutoff."""
    admissible_mass(mass)
    positive(f, 'f')
    if not math.isfinite(fraction) or not 0 < fraction < 1:
        raise ValueError('fraction must lie strictly between 0 and 1')
    admissible_mass(mass * fraction)
    return mass**3 * (1 - fraction**3) / (3 * ALPHA_BB * f)


@dataclass(frozen=True)
class Reference:
    """x=M/M0, s=t*alphaBB/M0^3, E in M0*c^2 units.

    Pin/c^2 = a M^2 with beta=a*M0^4/alphaBB; no density/capture inference.
    Both variants share all fields. Hawking is the ONLY switched term.
    """
    mass0: float
    beta: float
    f: float

    def __post_init__(self):
        admissible_mass(self.mass0)
        positive(self.f, 'f')
        if isinstance(self.beta, bool) or not math.isfinite(self.beta) or self.beta < 0:
            raise ValueError('beta must be finite and nonnegative')

    @property
    def time_scale(self):
        return self.mass0**3 / ALPHA_BB

    def rhs(self, state, variant):
        if variant not in ('H+', 'H0'):
            raise ValueError('unknown hypothesis')
        x = state[0]
        admissible_mass(x * self.mass0)
        pin = self.beta * x**2
        ph = self.f / x**2 if variant == 'H+' else 0.0
        return (pin - ph, pin, ph)  # dx/ds, dEin/ds, dEH/ds

    def solve(self, variant, end=0.2, steps=200, x0=1.0):
        """RK4; same mesh/method/IC in a paired solve, no endpoint extrapolation."""
        positive(end, 'end')
        positive(x0, 'x0')
        if not 0.5 <= x0 <= 2:
            raise ValueError('UNDEFINED: initial x outside declared [0.5,2] window')
        if isinstance(steps, bool) or not isinstance(steps, int) or steps < 1:
            raise ValueError('steps must be a positive integer')
        state = (x0, 0.0, 0.0)
        self.rhs(state, variant)
        dt = end / steps
        rows = [(0.0, *state)]
        for i in range(steps):
            k1 = self.rhs(state, variant)
            k2 = self.rhs(tuple(y + dt * k / 2 for y, k in zip(state, k1)), variant)
            k3 = self.rhs(tuple(y + dt * k / 2 for y, k in zip(state, k2)), variant)
            k4 = self.rhs(tuple(y + dt * k for y, k in zip(state, k3)), variant)
            state = tuple(y + dt * (a + 2*b + 2*c + d) / 6
                          for y, a, b, c, d in zip(state, k1, k2, k3, k4))
            if not all(math.isfinite(y) for y in state) or not 0.5 <= state[0] <= 2:
                raise ValueError('UNDEFINED: trajectory left declared x in [0.5,2] window')
            self.rhs(state, variant)
            rows.append(((i + 1) * dt, *state))
        return rows


def vacuum_exact(s, f):
    positive(f, 'f')
    if not math.isfinite(s) or s < 0 or 1 - 3 * f * s <= 0:
        raise ValueError('outside vacuum reference domain')
    return (1 - 3 * f * s)**(1/3)


def hzero_exact(s, beta):
    if not all(math.isfinite(v) for v in (s, beta)) or s < 0 or beta < 0 or beta*s >= 1:
        raise ValueError('outside supply reference domain')
    return 1 / (1 - beta * s)


def equilibrium(beta, f):
    positive(beta, 'beta')
    positive(f, 'f')
    x = (f / beta)**0.25
    return x, 4 * beta * x  # derivative >0: repelling scalar equilibrium


def earth_prediction():
    return {'status': 'UNDEFINED', 'mass_curve': None, 'lifetime': None,
            'capture_cross_section': None, 'Q_eq': None,
            'missing': ['energy-matched capture kernels', 'Fe-Ni-light-element EOS',
                        'transport matrices', 'charge matching', 'radiation feedback']}


def dimensions():
    """Exponents (kg,m,s,K), independent symbolic dimension arithmetic."""
    def mul(a, b): return tuple(x+y for x,y in zip(a,b))
    def power(a, n): return tuple(x*n for x in a)
    dg, dh, dc, dm, dk = (-1,3,-2,0), (1,2,-1,0), (0,1,-1,0), (1,0,0,0), (1,2,-2,-1)
    coeff = mul(mul(dh, power(dc, 6)), power(dg, -2))
    return {'P_H': mul(coeff, power(dm,-2)),
            'Mdot': mul(mul(coeff,power(dm,-2)),power(dc,-2)),
            'T_H': mul(mul(mul(mul(dh,power(dc,3)),power(dg,-1)),power(dm,-1)),power(dk,-1)),
            'r_s': mul(mul(dg,dm),power(dc,-2)),
            'alpha': mul(coeff,power(dc,-2))}
