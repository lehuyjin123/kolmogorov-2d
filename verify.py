"""Numerical sanity checks independent of the fitted predictors."""
from flow import ROOT, NU, Flow, np, rfft2, irfft2
import json


def advance(flow, w, t):
    for _ in range(round(t / flow.dt)):
        w = flow.step(w)
    return w


def probe(n, h, eps, seed):
    model = Flow(n, h, eps)
    w = advance(model, model.initial(seed), 1.)
    return model.observe(w), w


def check():
    m = Flow(64, .02, .1)
    y, x = np.mgrid[:m.n, :m.n] * (2*np.pi/m.n)
    w = advance(m, np.zeros_like(m.lam), 2.)
    ux = irfft2(m.vel[0]*w, norm="forward")
    exact = sum(a*np.sin(k*y)*(1-np.exp(-NU*k*k*2))/(NU*k*k)
                for k, a in [(4, 1.), (5, m.eps)]) / np.hypot(1, m.eps)
    checks = {"laminar_Linf": float(abs(ux-exact).max())}
    w = rfft2(np.cos(x)+np.cos(2*y), norm="forward") * m.mask
    n = irfft2(m.nonlinear(w), norm="forward")
    checks["advection_Linf"] = float(abs(n-1.5*np.sin(x)*np.sin(2*y)).max())
    w = advance(m, m.initial(19), 3.)
    transfer = m.scale*(m.nonlinear(w)*w.conj()).real
    checks["nonlinear_energy_residual"] = float(abs((transfer/np.maximum(m.k2, 1)).sum()))
    checks["nonlinear_enstrophy_residual"] = float(abs(transfer.sum()))
    assert max(checks.values()) < 1e-10, checks
    # Choose non-training seeds. Long paths decorrelate in chaotic systems,
    # so compare the full vorticity fields at t = 1, not at t = 650.
    for eps in (0., .1):
        errors = []
        for seed in (11, 13, 17):
            _, w0 = probe(64, .02, eps, seed)
            _, w1 = probe(64, .01, eps, seed)
            _, w2 = probe(64, .005, eps, seed)
            ref_obs, ref = probe(96, .005, eps, seed)
            # Embed the 64-grid spectrum into the 96-grid spectrum. Nyquist=0.
            padded = np.zeros_like(ref)
            padded[:32, :33] = w0[:32]
            padded[-32:, :33] = w0[-32:]
            ref_norm = np.linalg.norm(irfft2(ref, norm="forward"))
            rel_l2 = np.linalg.norm(irfft2(padded-ref, norm="forward"))/ref_norm
            order = np.log2(np.linalg.norm(w0-w1)/np.linalg.norm(w1-w2))
            errors.append([rel_l2, abs(m.observe(w0)[0]/ref_obs[0]-1), order])
        errors = np.array(errors)
        checks[f"eps_{eps}"] = {
            "max_vorticity_rel_L2": float(errors[:, 0].max()),
            "max_D_rel": float(errors[:, 1].max()),
            "min_temporal_order": float(errors[:, 2].min()),
        }
        assert errors[:, 0].max() < .01 and errors[:, 2].min() > 2.5, errors
    return checks


if __name__ == "__main__":
    report = json.dumps(check(), indent=2)
    print(report)
    (ROOT / "checks.json").write_text(report + "\n", encoding="utf-8")
