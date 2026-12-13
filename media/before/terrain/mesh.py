"""Bake a deterministic triangulated approximation to an ivory relief map.

Only the coast is geographic data. The heights, layers and framing are art
direction. Vertices are in tabletop units, west left, up north.
"""
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import Delaunay

HERE = Path(__file__).resolve().parent
SCALE = 180
COAST = '5504a1c71f1f88a8b2ca42e761b4244a96d8619d19891db07ee5299e78f9a5af'


def project():
    coast = HERE / 'taiwan.xy'
    if hashlib.sha256(coast.read_bytes()).hexdigest() != COAST:
        raise ValueError('The geography file changed')
    source = np.loadtxt(coast)
    assert np.array_equal(source[0], source[-1])
    local = source[:-1] - (source.max(0) + source.min(0)) / 2
    local[:, 0] *= np.cos(np.deg2rad(23.6))
    return local * (5.7 / np.ptp(local[:, 1]))


def inside(coast, points):
    x, y = points.T
    mask = np.zeros(len(x), bool)
    for a, b in zip(coast, np.roll(coast, -1, axis=0)):
        if a[1] != b[1]:
            cross = (y > a[1]) != (y > b[1])
            ix = a[0] + (y - a[1]) * ((b[0] - a[0]) / (b[1] - a[1]))
            mask ^= cross & (x < ix)
    return mask


def heights(coast):
    rng = np.random.default_rng(7012)
    y, x = np.mgrid[-3*SCALE:3*SCALE+1, -2*SCALE:2*SCALE+1] / SCALE
    mask = inside(coast, np.stack([x.ravel(), y.ravel()], axis=-1)).reshape(x.shape)
    sea = ndimage.distance_transform_edt(mask) / SCALE

    def noise(span=1):
        inp = rng.normal(size=(int(6 / span) + 8, int(4 / span) + 8))
        return ndimage.map_coordinates(inp, [(y + 3) / span + 3, (x + 2) / span + 3], order=3)

    def ease(a):
        t = np.clip(a, 0, 1)
        return t * t * (3 - 2*t)

    # Model a fan of sculpted ridges draining east and west, enlivened by
    # finer hatching using the same coordinate field. Keep a flat coast.
    u = x - .29*y - .035
    v = y + .32*x
    u -= .13*np.sin(2.14*v) - .11*np.cos(1.9*v + .4)
    u -= .06*noise(.33) + .033*noise(.11)
    v += .11*noise(.29) + .031*noise(.10)
    rib = .23 + .08*np.cos(2.6*v)
    main = np.exp(-np.abs(u * np.where(u < 0, 1.18, 1.55))**1.42)
    fold = (1 - .33*ease((np.abs(v)-1.05)/.60)) * (.68+.24*np.cos(.95*v))
    side = (.28*ease((-u+.5)/.4)*np.exp(-np.abs((u+.41)/rib)**1.8)*np.exp(-((v-.70)/1.35)**2))
    h = main * fold + side
    h += .13*noise(.52)+.045*noise(.18)
    ridge = np.zeros_like(x)
    for i in range(5):
        layer = noise(.32*.53**i)
        ridge += (.65-np.abs(layer))*.18*.56**i
    h *= (.89+ridge)
    h = np.maximum(0,h-.15)
    h = (.91*h+.07*noise(.075)*np.sqrt(h)) * ease(sea/.19)
    h *= ease((x+.78-.115*y)/.51)
    # The miniature factory sits on a flat assembly tab. Its position is illustrative.
    pad = np.maximum(np.abs(x+.19) - .29, np.abs(y-1.45) - .22)
    h *= ease(pad/.13)
    h = ndimage.gaussian_filter(h.clip(0), 1)
    return h, sea


def bake(out):
    xy = project()
    dem, sea = heights(xy)
    rng = np.random.default_rng(632)
    # Jittered, adaptive triangulation. Refine only missing boundary edges
    # until every original segment is constrained, even in small inlets.
    points = np.mgrid[-1.6:1.6:.018, -2.9:2.9:.018].reshape(2, -1).T.copy()
    points += rng.uniform(-.0075,.0075,size=points.shape)
    def sample(grid, points):
        return ndimage.map_coordinates(grid, ((points+[2,3])[:, ::-1]*SCALE).T, order=1)
    points = points[sample(sea, points) > .013]
    points = points[(sample(dem, points) > .035) | (rng.random(len(points)) < .23)]
    for _ in range(12):
        n = len(xy)
        vertices = np.concatenate((xy,points))
        mesh = Delaunay(vertices)
        no_edge = np.array([(i+1)%n not in mesh.vertex_neighbor_vertices[1][
            mesh.vertex_neighbor_vertices[0][i]:mesh.vertex_neighbor_vertices[0][i+1]]
            for i in range(n)])
        if not np.any(no_edge):
            break
        xy = np.insert(xy, np.where(no_edge)[0]+1, ((xy+np.roll(xy,-1,axis=0))*.5)[no_edge], axis=0)
    else:
        raise ValueError('Coastline could not be constrained')
    elements = mesh.simplices[inside(xy,vertices[mesh.simplices].mean(1))]
    z = sample(dem,vertices)
    z[:n] = 0
    values = np.column_stack((vertices,z))
    # An area invariant catches missed ears and mis-clipped bays.
    def cross(p,q):
        return p[:,0]*q[:,1] - p[:,1]*q[:,0]
    poly_area = cross(xy,np.roll(xy,-1,axis=0)).sum()*.5
    a,b,c = np.moveaxis(vertices[elements],1,0)
    computed = cross(b-a,c-a).sum()*.5
    assert np.isclose(poly_area,computed,atol=1e-7)
    print('vertices, triangles, coast, area, max height:', len(values),len(elements),n,computed,z.max())
    with out.open('wb') as f:
        f.write(np.array([len(values),len(elements),n],dtype='<u4').tobytes())
        f.write(values.astype('<f4').tobytes())
        f.write(elements.astype('<u4').tobytes())


if __name__ == '__main__':
    bake(Path(sys.argv[1]))
