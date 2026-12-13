"""Make the paper landscape, using the measured outline and illustrated interior.

X east, Y north, Z up. All sizes are in studio-model units, not metres.
"""
from pathlib import Path
import argparse
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi


ROOT = Path(__file__).resolve().parent


def clip(x):
    return np.clip(x, 0, 1)


def ease(x):
    t = clip(x)
    return t * t * (3-2*t)


def smooth(x, sigma):
    return ndi.gaussian_filter(x, sigma, mode='nearest', truncate=2.8)


def noise(shape, dy, dx, seed):
    """Smoothly interpolate stationary random values, on a repeatable grid."""
    rng = np.random.default_rng(seed)
    coarse = np.array(shape) / (dy, dx)
    field = rng.standard_normal(np.ceil(coarse).astype(int)+2, dtype='f')
    return ndi.zoom(field, np.array(shape)/np.array(field.shape), order=3, mode='reflect')


def silhouette(x, y):
    lon, lat = np.loadtxt(ROOT/'assets'/'taiwan.xy').T
    coast = list(zip(np.interp((lon-121.029) * 100 * math.cos(math.radians(23.6)), x, np.arange(len(x))),
                     np.interp((lat-23.596) * 100, y, np.arange(len(y)))))
    pic = Image.new('L', (len(x),len(y)), 0)
    ImageDraw.Draw(pic).polygon(coast,fill=255)
    mask = np.array(pic)>0
    return (ndi.distance_transform_edt(mask)-ndi.distance_transform_edt(~mask)).astype('f')*(x[1]-x[0])


def rgb(values):
    return np.array(values,'f')


def grade(index, palette):
    return np.stack([np.interp(index, np.arange(len(palette)), row).astype('f') for row in rgb(palette).T], axis=-1)


def paper(path):
    # A sample every quarter unit. The coastline is the outermost contour.
    S = 4
    x = np.arange(-100,100.01,1/S,dtype='f')
    y = np.arange(-180,180.01,1/S,dtype='f')
    shore = silhouette(x,y)
    shape = shore.shape
    X,Y = x[None,:], y[:,None]
    Z = smooth(shore, S*0.34)
    # A continuous handmade spine, split by a cut-paper eastern valley.
    u = X - Y*0.39 + 7*np.sin(.033*Y) - 3*np.cos(.052*Y)
    u += 3.1*noise(shape,36,60,4)
    v = Y + 3.2*noise(shape,66,58,12)
    def oval(cx, cy, sx, sy):
        return np.exp(-((u-cx)/sx)**2-((v-cy)/sy)**2)
    ridges = 0.73*oval(0,0,39,124) + 0.25*oval(-19,8,33,87)
    ridges += .46*oval(12,88,39,46) + .49*oval(-30,-101,25,48)
    ridges += .47*oval(52,40,10,62) + .46*oval(21,-48,21,56)
    ridges += .22*oval(6,137,30,33)
    for i,(amp,dy,dx) in enumerate(((.17,26,19),(.10,14,8),(.062,6,4),(.023,2.3,2.5),(.008,1,1.2))):
        ridges += amp*noise(shape,dy*S,dx*S,24+i)
    ridges *= ease((Z-1.5)/23)
    ridges += .24*ease((Z-6)/40)
    hills = clip(np.maximum(ridges, 0) / 1.60)
    levels = np.zeros_like(hills)
    # Soft chamfers catch the morning key, while vertical cuts retain layered edges.
    z = 1.8 * ease((Z+.52)/.64)
    for step,thickness in [(-.05,2.8),(.32,2.4),(.8,1.6),(1.65,1.7),(3.4,1.9),(6.4,1.85)]:
        edge = ease((Z-step+.43)/.86)
        z += thickness*edge
        levels += edge
    for i in range(14):
        edge=ease((hills-0.075-(i*.066))/.019)*ease((Z-2)/6)
        z += edge*(1.62 + i*.054)
        levels += edge
    z = smooth(z,1.08)
    stepped = smooth(levels,0.90)
    color = grade(stepped,[
        [76,74,56], [187,130,67], [219,171,105], [237,195,140], [248,212,165],
        [251,222,181],[238,226,192], [202,215,177], [158,196,162],[111,175,151],
        [78,156,140],[57,144,130],[47,133,121],[39,125,117],[46,129,118],
        [67,142,126],[88,157,138],[138,185,151],[189,207,165],[216,217,175],[243,229,190]])
    gy,gx = np.gradient(z,1/S)
    grad = np.sqrt(1+gx*gx+gy*gy)
    nz = 1/grad
    # Shadow key at northwest, extrapolating each point to the sun's horizon.
    shadow = np.zeros_like(z)
    occlusion = np.zeros_like(z)
    for distance in (0.6,1.15,1.9,2.7,3.8,5.2,7,9.6,13,17,23,31,41,55,72,92):
        sample = np.roll(z,(-int(.58*distance*S),int(.81*distance*S)),(0,1))
        sample[:, :int(.81*distance*S)] = 0
        sample[-int(.58*distance*S):] = 0
        slope = (sample-z)/distance
        t = ease((slope-.31)/.32)
        shadow = np.maximum(shadow, smooth(t,min(7,distance*.26*S)))
    for sigma,weight in ((.66,.41),(2,.30),(6,.21),(18,.11)):
        occlusion += weight*np.tanh(np.maximum(0,(smooth(z,sigma*S)-z)*2/sigma))
    ndl = np.maximum((.754*gx - .53*gy + .46)*nz,0)
    light = np.maximum(0, ndl*(1-shadow*.90))
    # Ambient bounce from the sea. Sunlight on the raw paper shifts toward honey.
    sky = .63 + .18*nz - .39*occlusion
    tint = np.minimum(1,light*.86)
    color *= (sky[...,None]*rgb([.84,.93,.995]) + tint[...,None]*rgb([1.19,.91,.645]))
    color += np.maximum(0,1-nz[...,None])*rgb([4,10,12])
    color += (1-nz[...,None])*light[...,None]*rgb([49,33,22])
    # Fibres are in model space, so grain travels with the relief.
    fiber = (noise(shape,3,6,953)*2 + noise(shape,1.25,1.7,236)*3)[...,None]
    color = np.minimum(255,np.maximum(0,color+fiber))
    # Roll off the hottest matte stock rather than clipping its rim.
    field = np.dstack([z, color]).astype('<f4')
    field.tofile(path/'terrain.bin')
    Image.fromarray(color[::-1].astype('uint8')).save(path/'relief.png')
    print('paper mesh',field.shape,'z',float(z.max()),flush=True)


def sea(path):
    S = 2
    x = np.arange(-730,730.01,1/S,dtype='f')
    y = np.arange(-580,760.01,1/S,dtype='f')
    SDF = silhouette(x,y)
    X,Y = x[None,:],y[:,None]
    shape = SDF.shape
    # Sun path across dark glazed paper. The sea's texture is editorial.
    sun = np.exp(-((X+.66*Y+54)/275)**2-((Y-254)/187)**2)
    shadow = np.zeros(shape,dtype='f')
    for dx,dy,w,b in [(4,-3,.70,2),(15,-12,.54,5),(30,-22,.49,8),(48,-32,.29,12)]:
        shadow=np.maximum(shadow, smooth(np.roll((SDF>=0).astype('f'),(dy*S,dx*S),(0,1)),b*S)*w)
    broad = .50*noise(shape,120,155,4410) + .22*noise(shape,52,86,9003)
    SDF = smooth(SDF, 3.0)
    d = np.maximum(-SDF,0)
    surface = np.zeros(shape,dtype='f')
    for seed,dy,dx,w in [(234,9,31,.24),(412,2.2,9,.42),(167,1,4,.34),(702,.4,2,.17)]:
        ripples = noise(shape,dy*S,dx*S,seed)
        surface += w*ripples
    color = np.zeros((*shape,3),dtype='f')
    color[:] = [9,53,57]
    color += (sun[...,None]**1.2)*rgb([68,58,43])
    color += np.exp(-d[...,None]/66)*rgb([5,31,29])
    color += (surface*.65+broad)[...,None]*rgb([4,8,8])
    color += (np.exp(-d/12)*(surface+1)*.6)[...,None]*rgb([6,34,31])
    # Grazing highlights and restrained echo lines in the water.
    glints = np.maximum(0,surface-.13)**3 * (sun**1.4)
    color += glints[...,None]*rgb([106,86,62])
    for band,w in [(6,.52),(12,.24),(20,.22),(30,.11),(44,.07),(62,.05)]:
        color += np.exp(-((d-band-.35*broad)/.59)**2)[...,None]*rgb([111,121,95])*w
    color *= (1-shadow[...,None]*rgb([.76,.74,.69]))
    field = np.clip(color,0,255).astype('uint8')
    field.tofile(path/'sea.bin')
    Image.fromarray(field[::-1]).resize((900,825)).save(path/'sea.png')
    print('sea',field.shape,flush=True)


if __name__ == '__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('directory',type=Path)
    cli.add_argument('--only', choices=['sea','paper'])
    flags=cli.parse_args()
    flags.directory.mkdir(parents=True,exist_ok=True)
    if flags.only!='sea':
        paper(flags.directory)
    if flags.only!='paper':
        sea(flags.directory)
