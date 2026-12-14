"""2-D periodic Kolmogorov flow. All arrays use [y, x], normalized spectra."""
import os
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"

from pathlib import Path
import time
import numpy as np
from scipy.fft import rfft2, irfft2, fftfreq, rfftfreq


ROOT = Path(__file__).resolve().parent
SAMPLE = 0.1
NU = 1 / 40


class Flow:
    def __init__(self, n, dt, eps):
        self.n, self.dt, self.eps = n, dt, eps
        x, y = rfftfreq(n, 1/n)[None, :], fftfreq(n, 1/n)[:, None]
        self.k2 = x*x + y*y
        k2_safe = np.maximum(self.k2, 1)
        self.mask = (np.maximum(x, abs(y))*3 < n) & (self.k2 > 0)
        self.vel = np.stack((1j*y/k2_safe, -1j*x/k2_safe))
        self.div = np.stack((-1j*x*self.mask, -1j*y*self.mask))
        self.scale = np.where(x == 0, 1., 2.) + 0*y
        self.half = np.exp(-0.5*NU*self.k2*dt)
        self.full = self.half**2
        # omega = d_x v - d_y u. The curl of (sin(ky), 0) equals -k cos(ky).
        self.lam = np.zeros_like(self.k2, dtype=complex)
        for k, a in ((4, 1.), (5, eps)):
            self.lam[[k, -k], 0] = -a/(2*k*NU*np.hypot(1, eps))
        self.work = np.empty((3, n, n//2 + 1), complex)

    def initial(self, seed):
        # Populate the same low frequencies on every resolution.
        rng = np.random.default_rng(seed)
        low = rfft2(rng.standard_normal((16, 16)), norm="forward")
        w = np.zeros_like(self.lam)
        w[:6, :6] = low[:6, :6]
        w[-5:, :6] = low[-5:, :6]
        w *= (self.k2 >= 1) & (self.k2 <= 25)
        return w / np.sqrt(np.sum(abs(w)**2*self.scale / np.maximum(self.k2, 1)))

    def nonlinear(self, w):
        self.work[0] = w
        np.multiply(self.vel, w, out=self.work[1:])
        state = irfft2(self.work, norm="forward", workers=1)
        flux = rfft2(state[1:] * state[0], norm="forward", workers=1)
        return self.div[0] * flux[0] + self.div[1] * flux[1]

    def step(self, w):
        # Kutta order three with integrating factor on (w - lam).
        # The linear part advances diffusion and both forcing modes exactly.
        h = self.dt
        z = w - self.lam
        k1 = self.nonlinear(w)
        k2 = self.nonlinear(self.lam + self.half*(z + (h/2)*k1))
        k3 = self.nonlinear(self.lam + self.full*(z - h*k1) + (2*h)*self.half*k2)
        return self.lam + self.full*(z + (h/6)*k1) + (2*h/3)*self.half*k2 + (h/6)*k3

    def observe(self, w):
        power = abs(w)**2*self.scale
        D = NU*power.sum()
        E = 0.5*(power/np.maximum(self.k2, 1)).sum()
        P = NU*(self.scale*w.conj()*self.lam).real.sum()
        return D, abs(w[0, 1]), E, P


def run(job):
    n, dt, eps, seed, burn, duration, label = job
    start = time.perf_counter()
    model = Flow(n, dt, eps)
    w = model.initial(seed)
    stride = round(SAMPLE/dt)
    assert abs(stride*dt-SAMPLE) < 1e-12
    rows = np.empty((round(duration/SAMPLE)+1, 4))
    with np.errstate(over="raise", invalid="raise"):
        for i in range(-round(burn/SAMPLE), len(rows)):
            if i >= 0:
                rows[i] = model.observe(w)
            if i < len(rows)-1:
                for _ in range(stride):
                    w = model.step(w)
    assert np.isfinite(rows).all()
    folder = ROOT / "runs"
    folder.mkdir(exist_ok=True)
    name = folder / f"{label}_{seed}_e{round(100*eps):02d}.npz"
    np.savez_compressed(name, n=n, dt=dt, eps=eps, seed=seed, burn=burn,
                        duration=duration, sample=SAMPLE, rows=rows,
                        columns=["D", "A", "E", "P"])
    print(f"{name.name}   {time.perf_counter()-start:.1f}s", flush=True)
