/** Render with Node.js 22+ and Inkscape 1.4. All geometry is original and illustrative. */
import {execFileSync} from 'node:child_process';
import {readFileSync, writeFileSync, readdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {strict as assert} from 'node:assert';

process.chdir(fileURLToPath(new URL('.', import.meta.url)));
const issuers = '../../../cases/tw20/issuers/';
const records = readdirSync(issuers).filter(f => /^\d{4}\.json$/.test(f))
  .map(f => JSON.parse(readFileSync(issuers + f)));
const cases = records.flatMap(r => r.packages);
const {cohort} = JSON.parse(readFileSync('../../../research/tw20/benchmark-design-v1.json'));
assert.equal(cohort.length, 20);
assert.deepEqual(records.map(r => r.code).sort(), [...cohort].sort());
assert.ok(records.every(r => r.packages.length === 2));
assert.equal(new Set(cases.map(p => p.id)).size, 40);
assert.equal(new Set(cases.map(p => p.family)).size, 6);
// Hand-drawn stylized coastline. The ridges are invented and the lights are
// outside the island, representing connections rather than any data locations.
const coast = [[379,44],[386,46],[391,56],[398,55],[404,62],[408,60],[419,66],[428,69],
  [437,76],[424,88],[413,100],[407,114],[407,129],[412,140],[401,146],[393,157],
  [384,179],[380,197],[389,208],[383,223],[379,251],[370,271],[366,286],[364,301],
  [354,324],[351,340],[352,352],[343,366],[335,383],[324,406],[303,431],[290,450],
  [278,467],[277,484],[269,495],[264,517],[265,537],[269,547],[255,542],[245,548],
  [240,532],[241,520],[237,505],[237,486],[227,472],[212,469],[202,453],[194,446],
  [182,418],[179,405],[173,396],[165,376],[170,358],[166,353],[161,347],[173,332],
  [168,315],[178,305],[175,297],[183,283],[181,271],[202,246],[211,238],[212,223],
  [226,211],[240,186],[254,173],[272,149],[283,125],[296,120],[311,100],[322,81],
  [348,75],[361,68],[364,57]];
const {sin, cos} = Math;
function pair(x, y) {
  assert.ok(Number.isFinite(x) && Number.isFinite(y));
  return x.toFixed(1) + ',' + y.toFixed(1);
}
function loop(points) {
  // Smooth via quadratic segments between successive edge midpoints.
  const mid = i => pair(...points[i].map((x,j) => (x + points[(i+1)%points.length][j])/2));
  return 'M'+mid(points.length-1)+'Q'+points.map((p,i) => pair(...p)+' '+mid(i)).join(' ')+'Z';
}

// West and east edges at hand-selected latitudes, in illustration coordinates.
const profiles = [
  [44,379,380], [61,366,402], [76,346,430], [91,320,416],
  [111,307,404], [137,283,401], [157,273,389], [183,260,377],
  [207,242,379], [234,223,375], [260,201,367], [283,191,361],
  [312,185,348], [345,178,345], [372,175,331], [398,187,319],
  [430,204,296], [452,217,281], [466,236,269], [493,243,259],
  [519,246,255], [545,254,255],
];
function crossSection(y) {
  const i = profiles.findIndex(([level]) => level >= y);
  const [y0,x1,x2] = profiles[i-1], [y1,x3,x4] = profiles[i];
  const f = (y-y0)/(y1-y0);
  const left = (1-f)*x1 + f*x3, right = (1-f)*x2 + f*x4;
  const half = (right-left)/2;
  const axis = left+half + half*(.15 + .11*sin(y/26) + .05*cos(y/11));
  return [left,axis,right];
}
function contours() {
  let svg = '';
  for (let k=1; k<=21; k++) {
    const a = k/23, low = 50+154*a, high = 537-204*a;
    const left = [], right = [];
    for (let j=0; j<=44; j++) {
      const y = low+(high-low)*j/44;
      const [x1,c,x2] = crossSection(y);
      const width = (1-a)*Math.min(1, Math.sqrt(Math.max(0,Math.min(y-low,high-y))/42));
      const wave = (x2-x1)/200*(3*cos(y/6+a*5) + 2*sin(y/13));
      left.push([c-width*(c-x1)+wave,y]);
      if (j>0 && j<44) right.unshift([c+width*(x2-c)+wave,y]);
    }
    svg += '<path opacity="'+(.86-.009*k).toFixed(2)+'" d="'+loop([...left,...right])+'"/>\n';
  }
  return svg;
}
const fields = `
<defs>
  <linearGradient id="line" x1="0" y1="0" x2=".8" y2="1">
    <stop stop-color="#f4ffce"/><stop offset=".42" stop-color="#b3efb1"/><stop offset=".84" stop-color="#61c6ab"/><stop offset="1" stop-color="#d6ffd9"/>
  </linearGradient>
  <radialGradient id="spark">
    <stop stop-color="#ffde85" stop-opacity=".9"/><stop offset=".25" stop-color="#ffbe5f" stop-opacity=".45"/><stop offset="1" stop-color="#f7b861" stop-opacity="0"/>
  </radialGradient>
  <path id="island" d="${loop(coast)}"/>
</defs>`;

// Sweep pairs of signals around the island in elliptical paths.
function orbital(radius, tilt, phases) {
  const ref = `translate(297 297) rotate(${tilt})`;
  let lines = `<g transform="${ref}"><ellipse rx="${radius}" ry="113" stroke="#91dcc9" stroke-opacity=".36"/>`;
  for (const theta of phases) {
    const xy = pair(radius*cos(theta), 113*sin(theta));
    lines += `<g transform="translate(${xy})">
      <circle r="26" fill="url(#spark)"/><circle r="9" stroke="#ffcf80" stroke-opacity=".7"/><circle fill="#ffcf80" r="4.2"/>
    </g>`;
  }
  return lines+'</g>';
}

const plate = transparent => `
<g fill="none" stroke-width="1.2">
  <circle cx="297" cy="297" r="278" stroke="#6bc9b4" opacity=".28" stroke-dasharray="1 6" stroke-width="3"/>
  <circle cx="297" cy="297" r="226" stroke="#6bc9b4" opacity=".19"/>
  ${orbital(272, -34, [0.24, 3.4])}
  ${orbital(250, 16, [0.35, 3.62])}
  ${orbital(247, 63, [0.19, 3.34])}
  <g stroke="#77dab8" opacity=".32">
    <use xlink:href="#island" transform="translate(-13 -13) scale(1.044)"/>
    <use xlink:href="#island" transform="translate(-26 -26) scale(1.088)" opacity=".7"/>
    <use xlink:href="#island" transform="translate(-39 -39) scale(1.132)" opacity=".55"/>
  </g>
  <use xlink:href="#island" fill="${transparent ? 'none' : '#0b5150'}" fill-opacity=".76" stroke="#c9ffc1" stroke-width="2.7"/>
  <g stroke="url(#line)" stroke-width="1.65">${contours()}</g>
</g>`;
const canvas = (w,h,title,content) => `<svg xmlns:xlink="http://www.w3.org/1999/xlink" xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="description">
<title id="description">${title}</title>
${fields}
${content}
</svg>
`;

writeFileSync('taiwan.svg',canvas(600,600,'Taiwan · Illustrative contours and connections · 臺灣輪廓示意圖',plate(true)));

function compose(banner) {
  const [width, height] = banner ? [1440,456] : [1280,640];
  const x = banner ? 82 : 78;
  const mount = banner ? 'translate(855 -1) scale(.77)' : 'translate(646 27) scale(.99)';
  const y = banner ? 54 : 89;
  const title = banner ? 238 : 342;
  const sub = banner ? 321 : 441;
  const traditional = banner ? 382 : 507;
  const titleSize = banner ? 134 : 126;
  const markup = `
<defs>
  <linearGradient id="ocean" x2="1" y2=".22">
    <stop stop-color="#073d3d"/><stop offset="1" stop-color="#0c5556"/>
  </linearGradient>
  <radialGradient id="light">
    <stop stop-color="#1d8d76" stop-opacity=".78"/><stop offset="1" stop-color="#199787" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="grid-fade" x1=".38" x2="1" y2="0">
    <stop stop-color="#fff" stop-opacity="0"/><stop offset=".62" stop-color="#fff"/>
  </linearGradient>
  <pattern id="grid" width="52" height="52" patternUnits="userSpaceOnUse">
    <path stroke="#88ddc6" d="M26 23v6m-3-3h6"/>
  </pattern>
  <mask id="fader"><rect width="100%" height="100%" fill="url(#grid-fade)"/></mask>
</defs>
<rect width="100%" height="100%" fill="url(#ocean)"/>
<ellipse cx="75%" cy="47%" rx="40%" ry="92%" fill="url(#light)"/>
<rect width="100%" height="100%" fill="url(#grid)" opacity=".35" mask="url(#fader)"/>
<g transform="${mount}">${plate(false)}</g>
<g transform="translate(${x} 0)" fill="#f8fbee" font-family="Open Sans, sans-serif">
  <g transform="translate(2 ${y})" fill="none">
    <path d="M2 6 14 34 23 14 30 34 42 6" stroke="#b3efb1" stroke-width="6" stroke-linejoin="round"/>
    <path d="M13 6 17 14 M31 6 28 13" stroke="#ffbc6d" stroke-width="4"/>
  </g>
  <text x="59" y="${y+30}" font-size="29" font-weight="600" letter-spacing="-1">World Standards Engine</text>
  <text x="-6" y="${title}" font-size="${titleSize}" font-weight="700" letter-spacing="-7">Taiwan <tspan fill="#b3efb1">20</tspan></text>
  <text y="${sub}" font-size="43" font-weight="600" letter-spacing="-1.2">40 decisions <tspan fill="#ffbc6d">·</tspan> 6 families</text>
  <text y="${traditional}" font-size="32" fill="#c2e4d9" font-family="Noto Sans CJK TC, sans-serif" letter-spacing="1.2" xml:lang="zh-Hant">臺灣決策研究・20 家上市公司</text>
</g>`;
  const name = banner ? 'banner' : 'social';
  writeFileSync(name+'.svg', canvas(width,height,
    'World Standards Engine · Taiwan 20 · 40 decisions · 6 families · 臺灣決策研究・20 家上市公司', markup));
  execFileSync('inkscape', [
    name+'.svg', '--export-filename='+name+'.png', '--export-png-color-mode=RGB_8',
    '--export-png-compression=9', '--export-png-use-dithering=false',
  ], {stdio: 'inherit'});
  const png = readFileSync(name+'.png');
  assert.equal(png.readUInt32BE(16), width);
  assert.equal(png.readUInt32BE(20), height);
  assert.ok(png.byteLength < 1000000);
}
compose(false);
compose(true);
