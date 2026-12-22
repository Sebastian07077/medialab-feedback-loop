// Stills of the directed (and optionally the original) version, for looking at before the full render.
// usage: node board.mjs PAGE.html WORKDIR OUTDIR --times 36.2,37.8 [--overrides direct_overrides.json] [--scale .5]
import fs from 'fs'; import path from 'path'; import { open } from './direct_lib.mjs';
const [,, page, work, outd, ...rest] = process.argv, arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; }; fs.mkdirSync(outd, {recursive: true});
const S = await open(path.resolve(page), work, {scale: +(arg('--scale') || .5), size: 1080}); if (arg('--overrides')) await S.p.evaluate(o => DIRECT.install(o), JSON.parse(fs.readFileSync(arg('--overrides'))));
for (const t of arg('--times').split(',').map(Number)) { const d = await S.p.evaluate(t => renderAt(t, .88), t); fs.writeFileSync(path.join(outd, `t${t.toFixed(2)}.jpg`), Buffer.from(d.split(',')[1], 'base64')); } await S.close();
