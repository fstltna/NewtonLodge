"""Plays NewtonLodge in the simulated Newton.

    python3 tests/test_game.py [-p] [folder for pictures]

-p tests NewtonLodge.pkg instead of the source."""
import sys, itertools
import newton
from newton import *
if '-p' in sys.argv: sys.argv.remove('-p'); newton.PKG = os.path.join(HERE, '..', 'NewtonLodge.pkg')
PICS = sys.argv[1] if len(sys.argv) > 1 else None
NEAR = [[1, 3], [0, 2, 4], [1, 5], [0, 4, 6], [1, 3, 5, 7], [2, 4, 8], [3, 7], [4, 6, 8], [5, 7]]
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
def ok(n): e = getattr(n.ip, 'errors', []); assert not e, e
def press(n, i): n.touch('win%d' % i, 5, 5); ok(n)
def pick(n, name): n.click('Games'); n.pick(name); ok(n)
def msg(n): return n.v('views')[sym('message')][sym('text')]
def status(n): return n.v('views')[sym('status')][sym('text')]
def phase(n): return str(n.v('gPhase')).lower()
def shot(n, f):
    if PICS: n.shot('%s/%s.png' % (PICS, f))
def seen(n, ms):
    """windows lit in turn, watched through the views' redrawing"""
    out = []; last = n.v('gFlashNo')
    for _ in range(ms // 10):
        n.run(10); f = n.v('gFlash')
        if f is not None and (n.v('gFlashNo') != last): out.append(f); last = n.v('gFlashNo')
        if phase(n) == 'play': break
    return out

n = Newton(seed=2); ok(n)
# --- Bedtime: solvable in exactly the number of taps it says, never fewer
for _ in range(25):
    n.click('New'); w = list(n.v('gWin')); par = n.v('gPar'); best = None
    for r in range(10):
        for c in itertools.combinations(range(9), r):
            x = w[:]
            for i in c:
                for j in [i] + NEAR[i]: x[j] ^= 1
            if not any(x): best = c; break
        if best is not None: break
    assert len(best) == par, (best, par); assert str(par) in msg(n)
    if _ == 0: shot(n, 'bedtime')
    for i in best: assert phase(n) == 'play'; press(n, i)
    assert phase(n) == 'over' and 'fewest' in msg(n); press(n, 0); assert not any(n.v('gWin'))
assert n.v('gBest')[0] == 25
# --- Lamplighter
pick(n, 'Lamplighter'); press(n, 3); assert phase(n) == 'idle'; n.click('Hear'); n.click('New')
for k in range(1, 26):
    s = seen(n, 60000); assert len(s) == k and s == list(n.v('gList')), (k, s)
    if k == 3: shot(n, 'lamp0'); n.click('Hear'); assert seen(n, 60000) == s
    for i in s: press(n, i)
    assert 'Right' in msg(n)
s = seen(n, 60000); n.run(500)
for q in range(3):
    assert phase(n) == 'play'; press(n, (s[0] + 1) % 9)
    if q < 2: assert seen(n, 60000) == s; n.run(500)
assert phase(n) == 'over' and n.v('gBest')[1] == 25
# leaving in the middle: old timers do nothing
n.click('New'); n.run(1300); pick(n, 'Bedtime'); w = list(n.v('gWin')); n.run(20000); assert list(n.v('gWin')) == w and phase(n) == 'play' and n.v('gFlash') is None; ok(n)
# --- Three Windows
pick(n, 'Three'); res = {'win': 0, 'lose': 0, 'draw': 0}; firsts = set()
for q in range(150):
    b = n.v('gBest')[2], n.v('gLosses'); firsts.add(sum(1 for x in n.v('gWin') if x))
    while phase(n) != 'over':
        w = n.v('gWin'); free = [i for i in range(9) if not w[i]]
        def fin(who): return [i for l in LINES for i in l if not w[i] and sum(1 for j in l if w[j] == who) == 2]
        press(n, (fin(2) or fin(3) or ([4] if 4 in free else [n.rng.choice(free)]))[0])
        if q == 3 and sum(1 for x in w if x) == 3: n.run(700); shot(n, 'three')
        elif phase(n) == 'show': press(n, 0); n.run(700)
    a = n.v('gBest')[2], n.v('gLosses'); w = n.v('gWin'); three = {w[l[0]] for l in LINES if w[l[0]] and w[l[0]] == w[l[1]] == w[l[2]]}
    k = 'win' if a[0] > b[0] else 'lose' if a[1] > b[1] else 'draw'; res[k] += 1; assert three == {'win': {2}, 'lose': {3}, 'draw': set()}[k]
    ok(n); n.click('New')
assert firsts == {0, 1} and res['win'] > 5 and res['draw'] > 5; print('three windows', res)
# --- Where's the Cat?: a player who reasons always finds it
def score(g, s): r = sum(a == b for a, b in zip(g, s)); return r, len(set(g) & set(s)) - r
pick(n, "Where's"); tries = []
for q in range(40):
    left = list(itertools.permutations(range(9), 3)); secret = tuple(n.v('gSecret')); assert len(set(secret)) == 3; k = 0
    while phase(n) != 'over':
        g = n.rng.choice(left); k += 1
        for i in g: press(n, i); press(n, i)
        sc = score(g, secret); left = [x for x in left if score(g, x) == sc]
        if phase(n) == 'show': assert '%d-%d-%d: %d right, %d near' % (g[0] + 1, g[1] + 1, g[2] + 1, *sc) in msg(n); n.run(1000)
        if k == 4 and q < 9 and phase(n) == 'play': press(n, g[0]); shot(n, 'cat'); n.run(100); n.v('gList').clear(); n.ip.send(n.base, 'SetAll', [0])
    tries.append(k); ok(n)
    assert (sc == (3, 0)) == ('You found' in msg(n)) and k <= 8
    if q == 0: shot(n, 'found')
    n.click('New')
assert n.v('gBest')[3] == min(tries); print('cat', sorted(tries))
while phase(n) != 'over':
    for i in [x for x in range(9) if x not in n.v('gSecret')][:3]: press(n, i)
    if n.v('gCount') == 7: lines7 = msg(n)
    n.run(1000)
assert 'got away' in msg(n) and lines7.count('\r') + lines7.count('\n') == 3, repr(lines7)
# --- Night Watch
pick(n, 'Night'); n.click('New'); got = 0
while got < 60:
    n.run(10); lit = [i for i in range(9) if n.v('gWin')[i]]; assert len(lit) <= 1
    if lit: press(n, lit[0]); got += 1
    assert n.v('gCount') == got
m = 0
while phase(n) != 'over':
    n.run(10)
    if phase(n) == 'play' and m == 0: press(n, (n.v('gAt') + 1) % 9); m = 1; assert 'Not that one' in msg(n)
    elif phase(n) == 'play' and m == 1: shot(n, 'watch'); m = 2
assert n.v('gMisses') == 3 and 'Too late' in msg(n) and n.v('gBest')[4] == 60 and not any(n.v('gWin'))
n.run(5000); assert phase(n) == 'over'
# --- Music Box
pick(n, 'Music'); n.click('Play'); tune = [0, 2, 4, 4, 7, 8]
for i in tune: press(n, i); n.run(400)
n.click('Play'); assert [n.v('gFlash')] + seen(n, 30000) == tune; n.run(500)
for i in range(70): press(n, i % 9); n.run(100)
assert len(n.v('gTune')) == 60 and 'full' in msg(n)
# --- help, about, prefs; saving
info = next(k for k in n.base[sym('kids')] if n.ip.lookup(k, sym('DoInfoHelp'), False)[1])
import textwrap
n.ip.send(info, 'DoInfoHelp', []); shot(n, 'help'); pages = 0
while n.v('gTextSlip'):
    t = n.v('gPageView')[sym('text')].replace('\r', '\n'); pages += 1; assert sum(max(1, len(textwrap.wrap(l, 48))) for l in t.split('\n')) <= 14, t
    n.click('Next' if pages < 3 else 'OK', n.v('gTextSlip'))
assert pages == 3; n.ip.send(info, 'DoInfoAbout', []); assert '1.0.0' in n.v('gPageView')[sym('text')]; n.click('OK', n.v('gTextSlip'))
c = n.sounds; press(n, 1); assert n.sounds == c + 1
n.ip.send(info, 'DoInfoPrefs', []); n.v('gSoundBox')[sym('viewValue')] = None; n.click('OK', n.v('gPrefsSlip')); press(n, 1); assert n.sounds == c + 1; ok(n)
want = list(n.v('gBest')), list(n.v('gTune')), n.v('gGame'), n.v('gLosses'); p = n.prefs; n.close(n.base); n.run(5000); ok(n)
n = Newton(seed=9, prefs=p); assert (list(n.v('gBest')), list(n.v('gTune')), n.v('gGame'), n.v('gLosses')) == want and n.v('gSoundOff')
# --- nothing overlaps, either way up
for w, h in ((320, 434), (480, 274), (434, 320), (320, 480)):
    n = Newton(w, h, seed=5); L = n.ip.send(n.base, 'Layout', []); q = [[b[sym(k)] for k in ('left', 'top', 'right', 'bottom')] for b in list(L[sym('wins')]) + list(L[sym('btns')]) + [L[sym('status')], L[sym('message')]]]
    for i, a in enumerate(q):
        assert a[0] >= 0 and a[1] >= 0 and a[2] <= w and a[3] <= h and a[2] - a[0] > 20 and a[3] - a[1] >= 13, a
        for b in q[:i]: assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b)
    pick(n, 'Three'); press(n, next(i for i in (4, 0) if not n.v('gWin')[i])); n.run(700); shot(n, 'size%d' % w) if h < 434 else None; ok(n)
print('all good')
