"""GEB Part 8 figure: a self-similar (Droste) picture and the same picture under the conformal twist that
de Smit and Lenstra found behind Escher's Print Gallery. The picture is an original one drawn here."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = 8.0           # each copy is R times smaller than the one around it (Escher used 256)
N = 900
def base(z):
    """Colour of the Droste picture at complex points z (any size): fold z into the annulus 1/R < |z|_inf <= 1."""
    m = np.maximum(np.abs(z.real), np.abs(z.imag))
    k = np.ceil(np.log(np.maximum(m, 1e-12)) / np.log(R) - 1e-9)   # how many times to scale up
    w = z / R**k                                                      # now 1/R < |w|_inf <= 1
    x, y = w.real, w.imag
    img = np.ones(z.shape + (3,)) * np.array([0.96, 0.94, 0.89])     # wall colour
    # floor boards in the bottom part
    floor = y < -0.55
    img[floor] = np.array([0.72, 0.55, 0.36])
    img[floor & ((np.floor((x + 1) * 9) % 2) == 0)] = np.array([0.66, 0.49, 0.31])
    # a window on the left with blue sky and bars
    win = (x > -0.9) & (x < -0.45) & (y > -0.2) & (y < 0.75)
    img[win] = np.array([0.55, 0.75, 0.93])
    bars = win & ((np.abs(x + 0.675) < 0.012) | (np.abs(y - 0.275) < 0.012))
    img[bars] = np.array([0.25, 0.2, 0.15])
    # a striped rug
    rug = (y < -0.62) & (y > -0.9) & (x > 0.1) & (x < 0.85)
    img[rug & ((np.floor((x - 0.1) * 14) % 2) == 0)] = np.array([0.79, 0.28, 0.22])
    img[rug & ((np.floor((x - 0.1) * 14) % 2) == 1)] = np.array([0.95, 0.8, 0.35])
    # the frame of the picture on the wall, which contains the whole scene again (|w|_inf <= 1/R is the next copy)
    fr = (np.maximum(np.abs(x), np.abs(y)) < 1.0 / R * 1.25) & (np.maximum(np.abs(x), np.abs(y)) > 1.0 / R)
    img[fr] = np.array([0.45, 0.3, 0.12])
    # outer border of each level
    edge = np.maximum(np.abs(x), np.abs(y)) > 0.97
    img[edge] = np.array([0.2, 0.25, 0.35])
    return img
s = np.linspace(-1, 1, N)
X, Y = np.meshgrid(s, -s)
Z = X + 1j * Y
straight = base(Z)
alpha = (2j * np.pi + np.log(R)) / (2j * np.pi)      # the de Smit–Lenstra exponent
with np.errstate(divide='ignore', invalid='ignore'):
    Zt = np.exp(alpha * np.log(Z))
twisted = base(np.where(np.isfinite(Zt), Zt, 0))
fig, axs = plt.subplots(1, 2, figsize=(10, 5.2), dpi=150)
for a, im, t in [(axs[0], straight, 'A picture that contains itself, 8 times smaller'),
                 (axs[1], twisted, 'The same picture under w = z^α, α = (2πi + ln 8)/2πi')]:
    a.imshow(im, extent=(-1, 1, -1, 1)); a.set_xticks([]); a.set_yticks([]); a.set_title(t, fontsize=10, loc='left')
fig.tight_layout(); fig.savefig('../../geb/canons-and-loops/fig_droste.png', bbox_inches='tight')
plt.imsave('../../geb/canons-and-loops/thumbnail.png', twisted[150:750, 150:750])
print('alpha', alpha)
