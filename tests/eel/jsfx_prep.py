#!/usr/bin/env python3
"""Split a JSFX (plus its imports) into EEL2 section files for jsfx_run.
Extended from an earlier local prep.py (original untouched).
usage: jsfx_prep.py Effect.jsfx outdir
writes outdir/{imports_init.eel, init.eel, slider.eel, block.eel, sample.eel, sliders.txt}"""
import re, sys, os
def sections(path):
    secs, imports, sliders, cur, buf = {}, [], [], None, []
    for line in open(path, encoding='utf-8').read().split('\n'):
        if line.startswith('@'):
            if cur: secs[cur] = '\n'.join(buf)
            cur = line.split()[0]; buf = []
        elif cur: buf.append(line)
        else:
            if line.startswith('import '): imports.append(line[7:].strip())
            m = re.match(r'slider(\d+):(?:(\w+)=)?\s*([-\d.]+)\s*<', line)
            if m: sliders.append((int(m.group(1)), m.group(2) or 'slider' + m.group(1), float(m.group(3))))
    if cur: secs[cur] = '\n'.join(buf)
    return secs, imports, sliders
def main(path, outdir):
    os.makedirs(outdir, exist_ok=True)
    secs, imports, sliders = sections(path)
    base = os.path.dirname(os.path.abspath(path))
    imp_init = []
    for imp in imports:
        s, _, _ = sections(os.path.join(base, imp))
        imp_init.append('// ---- import %s\n' % imp + s.get('@init', ''))
    open(os.path.join(outdir, 'imports_init.eel'), 'w').write('\n'.join(imp_init))
    for k in ['init', 'slider', 'block', 'sample', 'gfx', 'serialize']:
        open(os.path.join(outdir, k + '.eel'), 'w').write(secs.get('@' + k, ''))
    with open(os.path.join(outdir, 'sliders.txt'), 'w') as f:
        for n, name, d in sliders: f.write('%d %s %r\n' % (n, name, d))
main(sys.argv[1], sys.argv[2])
