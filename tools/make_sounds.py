"""Writes the sounds as NewtonScript constants (unsigned 8-bit samples).   python3 tools/make_sounds.py > src/sounds.ns"""
import math
RATE = 11013.215; w = 2 * math.pi / RATE
def const(name, v):
    v = bytes(max(0, min(255, int(128 + x))) for x in v); v += b'\x80' * (-len(v) % 4); h = v.hex().upper()
    return ("DefConst('%s, {\n    sndFrameType: 'simpleSound,\n    samples: MakeBinaryFromHex(\n%s, 'samples),\n"
            "    samplingRate: 11013.215,\n    dataType: 1,\n    compressionType: 0\n});\n\n") % (name, '\n'.join('    "%s"' % h[i:i + 96] for i in range(0, len(h), 96)))
def box(f, n=2600):
    """a music box: a quick start, a long fade and a faint high partial"""
    return [95 * min(1, i / 40) * (1 - i / n) ** 1.6 * (math.sin(i * w * f) + .3 * math.sin(i * w * f * 3) * (1 - i / n) ** 4) / 1.2 for i in range(n)]
print('// Sounds, made by tools/make_sounds.py\n')
for i, f in enumerate((523.25, 587.33, 659.26, 698.46, 783.99, 880, 987.77, 1046.5, 1174.66)): print(const('kLgNote%d' % (i + 1), box(f)), end='')
print("DefConst('kLgNotes, [%s]);\n" % ', '.join('kLgNote%d' % i for i in range(1, 10)))
print(const('kLgThudSnd', [105 * (1 - i / 2200) ** 2 * math.sin(i * w * 130 * (1 - .3 * i / 2200)) for i in range(2200)]), end='')
