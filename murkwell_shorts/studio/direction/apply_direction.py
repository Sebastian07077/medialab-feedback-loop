#!/usr/bin/env python3
"""Bakes direct.js and direct_overrides.json into a copy of the built page, so the render, stills, camera QA, animation QA and benchmark tools all see the directed version.
usage: python3 apply_direction.py ep8.html direct_overrides.json ep8_directed.html"""
import json, os, sys
page, ov, out = sys.argv[1:4]
lib = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'direct.js')).read(); data = json.dumps(json.load(open(ov))).replace('</', '<\\/')
s = open(page).read(); tail = f"""
// ---- direction pass (tools/apply_direction.py) ----
{lib}
{{ const set0 = window.setPlan; window.setPlan = p => {{ set0(p); return DIRECT.install({data}); }}; }}
"""
i = s.rfind('</script>'); assert i > 0, 'no module script in the page'
j = s.rfind('window.ready', 0, i); assert j > 0, 'page has no window.ready'
line = s.rfind('\n', 0, j) + 1; s = s[:line] + tail + s[line:]; open(out, 'w').write(s); print('wrote', out, len(json.load(open(ov)).get('shots', {})), 'directed shots')
