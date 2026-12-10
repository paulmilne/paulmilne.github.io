"""Two-node thermal model of the Cossor 501AC, and a fit to logged temperatures.

    python3 thermal.py                 # demo: synthetic data from assumed parameters, then fit
    python3 thermal.py history.csv     # fit real data exported from Home Assistant

The demo data are SYNTHETIC: generated from the assumed parameters below plus sensor-like noise,
to show that the fit can recover them. Replace them with a logged warm-up and cool-down.

Model (T_t: transformer winding surface, T_a: cabinet air, T_r: room):
    C_t dT_t/dt = P_t - (T_t - T_a)/R_t
    C_a dT_a/dt = P_a + (T_t - T_a)/R_t - (T_a - T_r)/R_a
"""
import sys
from pathlib import Path
import csv
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

POST = Path(__file__).resolve().parents[3] / "electronics" / "cossor-501ac-5"

# ASSUMED parameters (to be replaced by the fit to real data)
P_TOTAL = 40.0        # W, service sheet consumption; measure with a power-metering plug
ASSUMED = dict(P_t=5.0, R_t=8.0, C_t=600.0, R_a=0.35, C_a=3000.0)
T_ROOM = 20.0
ON_S, OFF_S, DT = 4 * 3600, 2 * 3600, 10.0


def system_matrix(p):
    a = 1 / (p["R_t"] * p["C_t"])
    b = 1 / (p["R_t"] * p["C_a"])
    c = 1 / (p["R_a"] * p["C_a"])
    return np.array([[-a, a], [b, -(b + c)]])


def time_constants(p):
    ev = np.linalg.eigvals(system_matrix(p))
    return sorted(-1 / ev.real)


def steady(p, p_total=P_TOTAL, t_room=T_ROOM):
    ta = t_room + p_total * p["R_a"]
    return ta + p["P_t"] * p["R_t"], ta


def simulate(p, t, power_on, t_room=T_ROOM, p_total=P_TOTAL, y0=None):
    """power_on: function of t returning 1 or 0."""
    def f(tt, y):
        on = power_on(tt)
        pt, pa = p["P_t"] * on, (p_total - p["P_t"]) * on
        tt_, ta_ = y
        return [(pt - (tt_ - ta_) / p["R_t"]) / p["C_t"],
                (pa + (tt_ - ta_) / p["R_t"] - (ta_ - t_room) / p["R_a"]) / p["C_a"]]
    y0 = y0 if y0 is not None else [t_room, t_room]
    sol = solve_ivp(f, (t[0], t[-1]), y0, t_eval=t, max_step=30, rtol=1e-6)
    return sol.y


def step_on(t_off):
    return lambda tt: 1.0 if tt < t_off else 0.0


def fit(t, tt_meas, ta_meas, t_room, t_off, p_total=P_TOTAL):
    names = ["P_t", "R_t", "C_t", "R_a", "C_a"]
    x0 = np.log([4.0, 5.0, 400.0, 0.5, 2000.0])          # deliberately not the true values

    def resid(lx):
        p = dict(zip(names, np.exp(lx)))
        y = simulate(p, t, step_on(t_off), t_room, p_total, y0=[tt_meas[0], ta_meas[0]])
        return np.concatenate([y[0] - tt_meas, y[1] - ta_meas])

    r = least_squares(resid, x0, x_scale=1.0)
    p = dict(zip(names, np.exp(r.x)))
    # rough standard errors in log space from the Jacobian
    dof = max(1, len(r.fun) - len(x0))
    s2 = (r.fun ** 2).sum() / dof
    cov = np.linalg.pinv(r.jac.T @ r.jac) * s2
    rel_err = np.sqrt(np.diag(cov))
    corr = cov / np.outer(rel_err, rel_err)
    return p, dict(zip(names, rel_err)), corr, np.sqrt(s2)


def synthetic(seed=1):
    rng = np.random.default_rng(seed)
    t = np.arange(0, ON_S + OFF_S + DT, DT)
    y = simulate(ASSUMED, t, step_on(ON_S))
    q = 0.0625                                          # DS18B20 12-bit step
    meas = [np.round((yy + rng.normal(0, 0.1, yy.size)) / q) * q for yy in y]
    return t, meas[0], meas[1]


def load_ha_csv(path, t_entity, a_entity, r_entity):
    """Home Assistant history CSV: entity_id,state,last_changed."""
    import pandas as pd
    df = pd.read_csv(path)
    df = df[df["entity_id"].isin([t_entity, a_entity, r_entity])].copy()
    df["state"] = pd.to_numeric(df["state"], errors="coerce")
    df["t"] = pd.to_datetime(df["last_changed"])
    wide = df.pivot_table(index="t", columns="entity_id", values="state").resample("10s").mean().interpolate()
    t = (wide.index - wide.index[0]).total_seconds().to_numpy()
    return t, wide[t_entity].to_numpy(), wide[a_entity].to_numpy(), float(wide[r_entity].mean())


if __name__ == "__main__":
    p = ASSUMED
    tts, tas = steady(p)
    tc = time_constants(p)
    print("== Assumed model")
    print(f"steady state: winding surface {tts:.1f} C, cabinet air {tas:.1f} C (room {T_ROOM} C)")
    print(f"time constants from the eigenvalues: {tc[0]/60:.1f} min and {tc[1]/60:.1f} min")
    print(f"simple products: R_t C_t = {p['R_t']*p['C_t']/60:.1f} min, R_a C_a = {p['R_a']*p['C_a']/60:.1f} min")

    if len(sys.argv) > 1:
        t, tt_m, ta_m, troom = load_ha_csv(sys.argv[1], "sensor.cossor_501ac_t2_winding_surface",
                                           "sensor.cossor_501ac_cabinet_air", "sensor.cossor_501ac_room")
        t_off = float(input("seconds from start when the set was switched off: "))
        label = "measured"
    else:
        t, tt_m, ta_m = synthetic()
        troom, t_off, label = T_ROOM, ON_S, "synthetic"

    pf, err, corr, rms = fit(t, tt_m, ta_m, troom, t_off)
    print(f"\n== Fit to {label} data ({len(t)} samples, residual {rms:.3f} C rms)")
    for k in pf:
        true = f"   (assumed {ASSUMED[k]:g})" if label == "synthetic" else ""
        print(f"  {k:4s} = {pf[k]:8.3f}  +/- {100*err[k]:4.1f} %{true}")
    print("  correlation P_t-R_t: %.2f, C_t-R_t: %.2f" % (corr[0, 1], corr[2, 1]))
    print(f"  well-determined combinations: P_t R_t = {pf['P_t']*pf['R_t']:.2f} K, "
          f"R_t C_t = {pf['R_t']*pf['C_t']/60:.1f} min, P_total R_a = {P_TOTAL*pf['R_a']:.2f} K")
    tcf = time_constants(pf)
    print(f"  fitted time constants {tcf[0]/60:.1f} and {tcf[1]/60:.1f} min; steady surface {steady(pf)[0]:.1f} C")

    yf = simulate(pf, t, step_on(t_off), troom, y0=[tt_m[0], ta_m[0]])
    if label == "synthetic":
        with open(POST / "fit_demo.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["t_min", "series", "kind", "T"])
            for i in range(0, len(t), 6):            # one point a minute
                w.writerow([f"{t[i]/60:.1f}", "winding surface", "synthetic data", f"{tt_m[i]:.3f}"])
                w.writerow([f"{t[i]/60:.1f}", "cabinet air", "synthetic data", f"{ta_m[i]:.3f}"])
                w.writerow([f"{t[i]/60:.1f}", "winding surface", "fit", f"{yf[0][i]:.3f}"])
                w.writerow([f"{t[i]/60:.1f}", "cabinet air", "fit", f"{yf[1][i]:.3f}"])
        print(f"wrote {POST/'fit_demo.csv'}")
