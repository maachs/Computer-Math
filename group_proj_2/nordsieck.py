"""Fixed-step Gear (BDF) integration in Nordsieck coordinates."""

from math import comb

import numpy as np


class NordsieckBDF:
    """Track a degree-q polynomial for a vector solution on a uniform grid.

    Supply q consecutive states, oldest first, ending at start_time. The
    nonlinear solver has the same interface as the notebook's Newton method.
    """

    def __init__(self, problem, history, start_time, step_size, solve, tolerance):
        history = np.asarray(history, dtype=float)
        if history.ndim != 2 or not 1 <= len(history) <= 4 or history.shape[1] == 0:
            raise ValueError("Expected one to four consecutive state vectors.")
        if not np.isfinite(step_size) or step_size <= 0:
            raise ValueError("The step size must be finite and positive.")
        self._problem = problem
        self._start_time = start_time
        self._step_size = step_size
        self._solve = solve
        self._tolerance = tolerance
        self._steps = 0

        order, dimension = history.shape
        self._identity = np.eye(dimension)
        self._shift = np.array([[comb(j, k) for j in range(order + 1)]
                                for k in range(order + 1)], dtype=float)
        # L(0) = 1 and L(-j) = 0 at each of the q previously accepted nodes.
        weights = np.polynomial.polynomial.polyfromroots(-np.arange(1, order + 1))
        self._weights = weights / weights[0]

        # P(s) interpolates the startup states, with s = (t - start_time) / h.
        # P'(0) = h*f supplies the final condition for the degree-q polynomial.
        coefficients = np.empty((order + 1, dimension))
        coefficients[0] = history[-1]
        coefficients[1] = step_size * problem.rhs(start_time, history[-1])
        if order > 1:
            offsets = -np.arange(1, order, dtype=float)[:, None]
            remainder = history[-2::-1] - coefficients[0] - offsets * coefficients[1]
            coefficients[2:] = np.linalg.solve(offsets ** np.arange(2, order + 1), remainder)
        self._coefficients = coefficients

    def step(self):
        """Advance one fixed step; a failed Newton solve leaves history intact."""
        h = self._step_size
        time = self._start_time + (self._steps + 1) * h
        predicted = self._shift @ self._coefficients
        slope_weight = self._weights[1]

        def residual(state):
            slope = predicted[1] + slope_weight * (state - predicted[0])
            return slope - h * self._problem.rhs(time, state)

        def jacobian(state):
            return slope_weight * self._identity - h * self._problem.jacobian(time, state)

        state, iterations = self._solve(residual, jacobian, predicted[0].copy(), self._tolerance)
        self._coefficients = predicted + self._weights[:, None] * (state - predicted[0])
        self._coefficients[0] = state
        self._steps += 1
        return state, iterations
