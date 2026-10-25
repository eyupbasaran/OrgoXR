# Toy experiments for OrgoXR density-splat notes (no PySCF available; analytic toy densities).
# 1) Error vs. number of non-negative anisotropic Gaussians for: (T1) a single p-orbital density
#    (nodal plane), (T2) a pi-bond density (nodal plane), (T3) a Slater-type sigma-bond density (cusps).
# 2) Signal-to-noise of frame differences: independently fitted frames vs warm-started frames.
import math, time, json, sys
import torch

torch.set_num_threads(8)
dt = torch.float64
torch.manual_seed(0)

def make_grid(L, n):
    xs = torch.linspace(-L, L, n, dtype=dt)
    X, Y, Z = torch.meshgrid(xs, xs, xs, indexing="ij")
    P = torch.stack([X.flatten(), Y.flatten(), Z.flatten()], 1)
    dV = float((xs[1] - xs[0]) ** 3)
    return P, dV

class GMM(torch.nn.Module):
    """Sum_j w_j N(r; mu_j, Sigma_j), w_j = softplus(u_j) >= 0, precision = L L^T (Cholesky, exp diag)."""
    def __init__(self, mu0, scale0, w0):
        super().__init__()
        K = mu0.shape[0]
        self.mu = torch.nn.Parameter(mu0.clone())
        self.logd = torch.nn.Parameter(torch.full((K, 3), -math.log(scale0), dtype=dt))
        self.off = torch.nn.Parameter(torch.zeros(K, 3, dtype=dt))
        self.u = torch.nn.Parameter(torch.log(torch.expm1(w0.clone())))
    def weights(self):
        return torch.nn.functional.softplus(self.u)
    def forward(self, P):
        K = self.mu.shape[0]
        d = torch.exp(self.logd)
        L = torch.zeros(K, 3, 3, dtype=dt)
        L[:, 0, 0] = d[:, 0]; L[:, 1, 1] = d[:, 1]; L[:, 2, 2] = d[:, 2]
        L[:, 1, 0] = self.off[:, 0]; L[:, 2, 0] = self.off[:, 1]; L[:, 2, 1] = self.off[:, 2]
        w = self.weights()
        diff = P[None, :, :] - self.mu[:, None, :]
        y = torch.einsum("knd,kde->kne", diff, L)
        q = (y ** 2).sum(-1)
        amp = w * torch.exp(self.logd.sum(-1)) / (2 * math.pi) ** 1.5
        return (amp[:, None] * torch.exp(-0.5 * q)).sum(0)

def fit(rho, P, dV, K, iters=1500, lr=0.03, init=None, seed=0, Ne=2.0):
    g = torch.Generator().manual_seed(seed)
    if init is None:
        idx = torch.multinomial(rho / rho.sum(), K, replacement=True, generator=g)
        mu0 = P[idx] + 0.05 * torch.randn(K, 3, dtype=dt, generator=g)
        model = GMM(mu0, 0.6, torch.full((K,), Ne / K, dtype=dt))
    else:
        model = init
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    denom = (rho ** 2).sum()
    for it in range(iters):
        opt.zero_grad()
        r = model(P)
        loss = ((r - rho) ** 2).sum() / denom
        loss.backward()
        opt.step()
    with torch.no_grad():
        r = model(P)
        relL1 = float((r - rho).abs().sum() / rho.sum())
        relL2 = float(torch.sqrt(((r - rho) ** 2).sum() / denom))
        count_closed = float(model.weights().sum())
        count_grid = float(r.sum() * dV)
    return model, dict(K=K, relL1=relL1, relL2=relL2, count_closed=count_closed,
                       count_err_pct=100 * (count_closed - Ne) / Ne, count_grid=count_grid)

def copy_model(m):
    m2 = GMM(m.mu.detach(), 1.0, m.weights().detach())
    with torch.no_grad():
        m2.logd.copy_(m.logd); m2.off.copy_(m.off); m2.u.copy_(m.u)
    return m2

def normalize(rho, dV, Ne=2.0):
    return rho * (Ne / (rho.sum() * dV))

out = {}
t0 = time.time()
# ---------- Targets ----------
P1, dV1 = make_grid(4.5, 32)
x, y, z = P1[:, 0], P1[:, 1], P1[:, 2]
T1 = normalize(x ** 2 * torch.exp(-(x ** 2 + y ** 2 + z ** 2)), dV1)            # |p_x|^2, 2 e
zA, zB = 1.265, -1.265                                                           # C=C 1.34 A
psi_pi = x * (torch.exp(-0.5 * (x**2 + y**2 + (z - zA)**2)) + torch.exp(-0.5 * (x**2 + y**2 + (z - zB)**2)))
P2, dV2 = make_grid(5.0, 36)
x2, y2, z2 = P2[:, 0], P2[:, 1], P2[:, 2]
psi_pi = x2 * (torch.exp(-0.5 * (x2**2 + y2**2 + (z2 - zA)**2)) + torch.exp(-0.5 * (x2**2 + y2**2 + (z2 - zB)**2)))
T2 = normalize(psi_pi ** 2, dV2)

def sigma_bond(P, R, zeta=1.24):
    a = torch.tensor([0, 0, R / 2], dtype=dt); b = torch.tensor([0, 0, -R / 2], dtype=dt)
    ra = (P - a).norm(dim=1); rb = (P - b).norm(dim=1)
    return (torch.exp(-zeta * ra) + torch.exp(-zeta * rb)) ** 2

P3, dV3 = make_grid(5.0, 36)
T3 = normalize(sigma_bond(P3, 1.40), dV3)

for name, (rho, P, dV) in {"T1_p_orbital_density": (T1, P1, dV1),
                           "T2_pi_bond_density": (T2, P2, dV2),
                           "T3_slater_sigma_bond": (T3, P3, dV3)}.items():
    res = []
    for K in [1, 2, 4, 8, 16, 32]:
        _, r = fit(rho, P, dV, K, iters=1500, lr=0.03, seed=K)
        res.append(r)
        print(name, r, f"t={time.time()-t0:.0f}s", flush=True)
    out[name] = res

# ---------- Frame-difference experiment (sigma bond, R: 1.40 -> 1.42 bohr) ----------
TA = normalize(sigma_bond(P3, 1.40), dV3)
TB = normalize(sigma_bond(P3, 1.42), dV3)
dTrue = TB - TA
diff_res = []
for K in [8, 16]:
    mA, rA = fit(TA, P3, dV3, K, iters=2000, seed=11)
    mB_ind, rB = fit(TB, P3, dV3, K, iters=2000, seed=12)            # independent init
    mB_ws, rBw = fit(TB, P3, dV3, K, iters=500, lr=0.005, init=copy_model(mA))  # warm start
    with torch.no_grad():
        fA = mA(P3); fBi = mB_ind(P3); fBw = mB_ws(P3)
        rel_dL1_ind = float(((fBi - fA) - dTrue).abs().sum() / dTrue.abs().sum())
        rel_dL1_ws = float(((fBw - fA) - dTrue).abs().sum() / dTrue.abs().sum())
        signal = float(dTrue.abs().sum() * dV3)
        frame_err = float((fA - TA).abs().sum() * dV3)
    r = dict(K=K, frameA_relL1=rA["relL1"], frameB_ind_relL1=rB["relL1"], frameB_ws_relL1=rBw["relL1"],
             L1_of_true_delta_electrons=signal, L1_frameA_error_electrons=frame_err,
             rel_err_delta_independent=rel_dL1_ind, rel_err_delta_warmstart=rel_dL1_ws)
    diff_res.append(r)
    print("DIFF", r, f"t={time.time()-t0:.0f}s", flush=True)
out["frame_difference"] = diff_res

with open(sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
print("done", time.time() - t0)
