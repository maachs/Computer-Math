from dataclasses import dataclass, field
from typing import Callable

import numpy as np


@dataclass
class OdeSystem:
    variables: tuple
    rhs: Callable
    start: np.ndarray
    t_end: float
    t_start: float = 0.0
    jacobian: Callable = None
    units: dict = field(default_factory=dict)

    def __post_init__(self):
        self.start = np.asarray(self.start, dtype=float)
        if self.jacobian is None:
            self.jacobian = finite_difference_jacobian(self.rhs)


def finite_difference_jacobian(rhs):
    def jacobian(t, y):
        base = rhs(t, y)
        columns = []
        for i in range(len(y)):
            shift = 1e-7 * max(1.0, abs(y[i]))
            moved = y.copy()
            moved[i] += shift
            columns.append((rhs(t, moved) - base) / shift)
        return np.column_stack(columns)

    return jacobian


def blood_clotting(alpha=2.0, beta=0.0015, gamma=5.0, theta0=3.0, phi0=0.0525, capacity=5.0,
                   kappa1=0.05, kappa2=0.35, start=(0.5, 0.0), t_end=40.0):
    def rhs(t, y):
        theta, phi = y
        return np.array([
            alpha * theta**2 / (theta + theta0) - kappa1 * theta - gamma * theta * phi,
            beta * theta * (1 - phi / capacity) * (1 + (phi / phi0)**2) - kappa2 * phi,
        ])

    def jacobian(t, y):
        theta, phi = y
        boost = 1 + (phi / phi0)**2
        return np.array([
            [alpha * theta * (theta + 2 * theta0) / (theta + theta0)**2 - kappa1 - gamma * phi, -gamma * theta],
            [beta * (1 - phi / capacity) * boost,
             beta * theta * (2 * phi / phi0**2 * (1 - phi / capacity) - boost / capacity) - kappa2],
        ])

    return OdeSystem(("θ", "φ"), rhs, start, t_end, jacobian=jacobian, units={"t": "мин", "y": "нМ"})


def robertson(start=(1.0, 0.0, 0.0), t_end=40.0):
    def rhs(t, y):
        y1, y2, y3 = y
        return np.array([
            -0.04 * y1 + 1e4 * y2 * y3,
            0.04 * y1 - 1e4 * y2 * y3 - 3e7 * y2**2,
            3e7 * y2**2,
        ])

    def jacobian(t, y):
        y1, y2, y3 = y
        return np.array([
            [-0.04, 1e4 * y3, 1e4 * y2],
            [0.04, -1e4 * y3 - 6e7 * y2, -1e4 * y2],
            [0.0, 6e7 * y2, 0.0],
        ])

    return OdeSystem(("y₁", "y₂", "y₃"), rhs, start, t_end, jacobian=jacobian)
