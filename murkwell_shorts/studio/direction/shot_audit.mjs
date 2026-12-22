// Measures and judges every shot of a built episode page BEFORE it is rendered.
// usage: node shot_audit.mjs PAGE.html WORKDIR --out audit.json [--plan scene_plan.json] [--overrides direct_overrides.json] [--speakers speakers.json]
import fs from 'fs'; import path from 'path'; import { open, talkOf } from './direct_lib.mjs';
const [,, page, work, ...rest] = process.argv, arg = k => { const i = rest.indexOf(k); return i >= 0 ? rest[i + 1] : null; }, J = f => f && fs.existsSync(f) ? JSON.parse(fs.readFileSync(f)) : null;
const S = await open(path.resolve(page), work), plan = J(arg('--plan')), ov = J(arg('--overrides')) || {}, talk = talkOf(S.tl, J(arg('--speakers')) || J(path.join(work, 'speakers.json')) || {});
const n = await S.p.evaluate(o => DIRECT.install(o), ov), rows = []; for (let i = 0; i < n; i++) rows.push(await S.p.evaluate(i => DIRECT.measure(i), i));
const R = await S.p.evaluate(([rows, talk, pl]) => { const byI = pl && Object.fromEntries(SHOTS.map((s, i) => [i, pl.shots.find(q => (s.a + s.b) / 2 >= q.from && (s.a + s.b) / 2 < q.to)]).filter(x => x[1])); const r = DIRECT.judge(rows, {talk, plan: byI}); return {summary: DIRECT.summary(r), shots: r.map(({cells, castPerf, ...x}) => x)}; }, [rows, talk, plan]);
fs.writeFileSync(arg('--out') || 'audit.json', JSON.stringify(R, null, 1)); console.log(JSON.stringify(R.summary, null, 1));
R.shots.filter(s => s.fails.length).forEach(s => console.log(`shot ${s.i} ${s.a}-${s.b}s ${s.scene} ${s.subject || s.kind}: ` + s.fails.map(f => `${f.code} (${f.why})`).join('; '))); await S.close();
