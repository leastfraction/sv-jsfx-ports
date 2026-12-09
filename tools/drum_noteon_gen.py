#!/usr/bin/env python3
"""Translate the NOTE_ON preset switch of psynths_drumsynth.cpp (switch( nn ) ... ) into EEL2.

Output: an EEL2 function body fragment that writes the per-voice fields into memory
(voice base address `ch`, field offsets F_<name>), using sv_idiv() for every C integer '/'.
Usage: drum_noteon_gen.py psynths_drumsynth.cpp > drum_noteon.eel
"""
import ast, re, sys

src = open(sys.argv[1]).read()
start = src.index('switch( nn )', src.index('case PS_CMD_NOTE_ON'))
# take the balanced block after 'switch( nn )'
i = src.index('{', start); depth = 0
for j in range(i, len(src)):
    if src[j] == '{': depth += 1
    elif src[j] == '}':
        depth -= 1
        if depth == 0: break
code = src[start:j + 1]

TOK = re.compile(r'\s*(->|==|!=|<=|>=|\+=|-=|\*=|/=|<<|>>|&&|\|\||[A-Za-z_]\w*|\d+|.)', re.S)
toks = [t for t in TOK.findall(code) if t.strip()]
pos = 0
def peek(k=0): return toks[pos + k] if pos + k < len(toks) else None
def take(x=None):
    global pos
    t = toks[pos]
    if x is not None and t != x: raise SyntaxError('expected %r got %r at %d: %s' % (x, t, pos, ' '.join(toks[pos-10:pos+10])))
    pos += 1; return t

FIELDS = set()
CONST = {'HT_TYPE_BAND': '0', 'HT_TYPE_HIGH': '1', 'HT_TYPE_PURE': '8'}
LOCALS = {'nn', 'oct', 'bd_env', 'bd_tone', 'bd_len', 'ht_len', 'sd_len', 'sd_tone', 'div'}

def expr_until(stops):
    """collect tokens of an expression (balanced parens) until one of stops at depth 0"""
    global pos
    out = []; d = 0
    while True:
        t = peek()
        if d == 0 and t in stops: break
        if t == '(': d += 1
        if t == ')':
            if d == 0: break
            d -= 1
        out.append(take())
    return out

def to_py(ts):
    s = []
    k = 0
    while k < len(ts):
        t = ts[k]
        if t == 'chan' and ts[k + 1] == '->':
            name = ts[k + 2]; FIELDS.add(name); s.append('CH_' + name); k += 3; continue
        if t == 'data' and ts[k + 1] == '->':
            s.append(ts[k + 2]); k += 3; continue
        if t in CONST: s.append(CONST[t]); k += 1; continue
        if t == '&&': s.append(' and '); k += 1; continue
        if t == '||': s.append(' or '); k += 1; continue
        s.append(t); k += 1
    return ' '.join(s)

def eel(node):
    if isinstance(node, ast.Constant): return str(node.value)
    if isinstance(node, ast.Name):
        n = node.id
        if n.startswith('CH_'): return 'ch[F_%s]' % n[3:]
        if n.startswith('ctl_'): return n
        if n in LOCALS: return 'ds_' + n
        raise ValueError('unknown name ' + n)
    if isinstance(node, ast.Subscript):
        b = node.value.id; assert b.startswith('CH_')
        return 'ch[F_%s + %s]' % (b[3:], eel(node.slice))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub): return '(-%s)' % eel(node.operand)
    if isinstance(node, ast.BinOp):
        a, b = eel(node.left), eel(node.right)
        if isinstance(node.op, ast.Div): return 'sv_idiv(%s, %s)' % (a, b)
        op = {ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.BitAnd: '&'}[type(node.op)]
        return '(%s %s %s)' % (a, b, op) if False else '(%s %s %s)' % (a, op, b)
    if isinstance(node, ast.Compare):
        assert len(node.ops) == 1
        op = {ast.Eq: '===', ast.NotEq: '!==', ast.Lt: '<', ast.Gt: '>', ast.LtE: '<=', ast.GtE: '>='}[type(node.ops[0])]
        return '(%s %s %s)' % (eel(node.left), op, eel(node.comparators[0]))
    raise ValueError(ast.dump(node))

def cexpr(ts): return eel(ast.parse(to_py(ts).replace('/', '/'), mode='eval').body)

def lvalue(ts):
    return cexpr(ts)

IND = '  '
def stmt(lv):
    """parse one statement, return list of EEL lines"""
    t = peek()
    if t == '{':
        take('{'); out = []
        while peek() != '}': out += stmt(lv)
        take('}'); return out
    if t == 'switch':
        take('switch'); take('('); sel = cexpr(expr_until([')'])); take(')'); take('{')
        cases = []   # (labels, body lines)
        labels = []; body = []
        while peek() != '}':
            if peek() == 'case':
                take('case'); v = take(); take(':')
                if body: raise SyntaxError('fallthrough into case %s' % v)
                labels.append(v); continue
            if peek() == 'default':
                take('default'); take(':')
                if body: raise SyntaxError('fallthrough into default')
                labels.append(None); continue
            if peek() == 'break':
                take('break'); take(';'); cases.append((labels, body)); labels = []; body = []; continue
            body += stmt(lv + 1)
        take('}')
        if labels or body: raise SyntaxError('unterminated case')
        out = []; first = True
        default = None
        for labs, b in cases:
            if None in labs: default = b; labs = [l for l in labs if l is not None]
            if not labs: continue
            cond = ' || '.join('%s === %s' % (sel, l) for l in labs)
            out.append(('' if first else ') : ') + '(%s) ? (' % cond); first = False
            out += [IND + x for x in (b or ['0;'])]
        if not first:
            if default: out.append(') : ('); out += [IND + x for x in default]
            out.append(');')
        return out
    if t == 'if':
        take('if'); take('('); cond = cexpr(expr_until([')'])); take(')')
        a = stmt(lv + 1); b = None
        if peek() == 'else': take('else'); b = stmt(lv + 1)
        out = ['%s ? (' % cond] + [IND + x for x in (a or ['0;'])]
        if b is not None: out += [') : ('] + [IND + x for x in (b or ['0;'])]
        out.append(');'); return out
    if t == 'int':
        take('int'); name = take(); take('='); v = cexpr(expr_until([';'])); take(';')
        return ['ds_%s = %s;' % (name, v)]
    # assignment
    lhs = expr_until(['=', '+=', '-=', '*=', '/='])
    op = take(); rhs = cexpr(expr_until([';'])); take(';')
    L = lvalue(lhs)
    if op == '=': return ['%s = %s;' % (L, rhs)]
    if op == '/=': return ['%s = sv_idiv(%s, %s);' % (L, L, rhs)]
    return ['%s %s %s;' % (L, op, rhs)]

lines = stmt(0)
if pos != len(toks): raise SyntaxError('trailing tokens')
print('// ---- generated by tools/drum_noteon_gen.py from psynths_drumsynth.cpp (PS_CMD_NOTE_ON, switch( nn ))')
print('// fields written: ' + ' '.join(sorted(FIELDS)))
print('\n'.join(lines))
