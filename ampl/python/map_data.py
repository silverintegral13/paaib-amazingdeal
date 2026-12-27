"""City positions and the India outline for the maps.
The case gives distances but no coordinates. The distances are straight-line distances on the
globe, so they fix the shape of the map. Eleven well-known cities are then used to turn it the right way."""
import json
from pathlib import Path
import numpy as np
BASE = Path(__file__).resolve().parent.parent
R = 6378.137                      # earth radius in km; with this value the case distances are matched to within 1 metre
KNOWN = {1: (28.6139, 77.2090), 2: (19.0760, 72.8777), 3: (12.9716, 77.5946), 4: (17.3850, 78.4867), 5: (13.0827, 80.2707),
         6: (22.5726, 88.3639), 7: (23.0225, 72.5714), 10: (26.9124, 75.7873), 17: (23.2599, 77.4126), 31: (34.0837, 74.7973),
         37: (26.1445, 91.7362)}   # city number: latitude, longitude

def distances():
    body = (BASE / "AmazingDeal.dat").read_text().split("param D:")[1].split(":=", 1)[1].split(";")[0]
    return np.array([[float(v) for v in l.split()[1:]] for l in body.splitlines() if l.strip()])

def positions(D):
    """Longitude and latitude of every city."""
    val, vec = np.linalg.eigh(np.cos(D / R))
    U = vec[:, -3:] * np.sqrt(val[-3:])
    la, lo = np.radians(np.array(list(KNOWN.values()))).T
    Q = np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
    a, _, b = np.linalg.svd(U[[i - 1 for i in KNOWN]].T @ Q)
    W = U @ a @ b
    W /= np.linalg.norm(W, axis=1)[:, None]
    return np.degrees(np.c_[np.arctan2(W[:, 1], W[:, 0]), np.arcsin(W[:, 2])])

def outline():
    """Official boundary of India (Survey of India), simplified. Source: github.com/datameet/maps, india-soi.geojson."""
    return json.loads((BASE / "python" / "india_boundary.json").read_text())
