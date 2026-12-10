"""GEB Part 8 figure: a clock face made into a Droste picture (a smaller copy of the whole clock fills its centre,
and so on inward), and the same picture under the conformal twist that de Smit and Lenstra found behind Escher's
Print Gallery. Input: clockface.png in this folder."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
from scipy.ndimage import map_coordinates

img = np.asarray(Image.open('clockface.png').convert('RGBA')).astype(float) / 255
CX, CY, RAD = 674.0, 665.0, 668.0      # centre and outer radius of the clock in pixels
R_IN = 306.0                           # radius of the plain centre that the next copy fills
R = RAD / R_IN                         # each copy is R times smaller than the one around it
N = 1100

def sample(z):
    """Colour of the Droste clock at complex points z (|z| = 1 is the clock's rim)."""
    r = np.abs(z)
    k = np.ceil(np.log(np.maximum(r, 1e-12)) / np.log(R) - 1e-9)   # fold into the annulus 1/R < |w| <= 1
    w = z / R ** k
    x = CX + RAD * w.real
    y = CY - RAD * w.imag
    out = np.stack([map_coordinates(img[..., c], [y, x], order=1, mode='nearest') for c in range(4)], -1)
    rgb = out[..., :3] * out[..., 3:] + (1 - out[..., 3:])           # composite on white
    return rgb

s = np.linspace(-1, 1, N)
X, Y = np.meshgrid(s, -s)
Z = X + 1j * Y
straight = sample(Z)
straight[np.abs(Z) > 1] = 1.0
alpha = (2j * np.pi + np.log(R)) / (2j * np.pi)                      # the de Smit–Lenstra exponent
with np.errstate(divide='ignore', invalid='ignore'):
    Zt = np.exp(alpha * np.log(np.where(Z == 0, 1e-9, Z)))
twisted = np.clip(sample(Zt), 0, 1)
straight = np.clip(straight, 0, 1)

fig, axs = plt.subplots(1, 2, figsize=(11, 5.7), dpi=150)
for a, im, t in [(axs[0], straight, f'A clock whose centre holds the whole clock, {R:.1f} times smaller'),
                 (axs[1], twisted, 'The same picture under $w = z^{\\alpha}$, $\\alpha = (2\\pi i + \\ln R)/2\\pi i$')]:
    a.imshow(im, extent=(-1, 1, -1, 1)); a.set_xticks([]); a.set_yticks([]); a.set_title(t, fontsize=10, loc='left')
    for sp in a.spines.values(): sp.set_visible(False)
fig.tight_layout(); fig.savefig('../../geb/canons-and-loops/fig_droste.png', bbox_inches='tight', dpi=110)
Image.fromarray((twisted[200:900, 200:900] * 255).astype(np.uint8)).resize((500, 500)).save('../../geb/canons-and-loops/thumbnail.png')
print('R', R, 'alpha', alpha)
