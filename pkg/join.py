#!/usr/bin/env python3
"""Puts src/ together as NewtonLodge.ns (Unix line ends) and NewtonLodge.f (Mac line ends, for NTK)."""
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = ''.join(open(root + '/src/%s.ns' % f).read().rstrip('\n') + '\n\n' for f in 'views sounds base'.split())
assert t.isascii() and '\r' not in t and '\t' not in t
open(root + '/NewtonLodge.ns', 'w').write(t); open(root + '/NewtonLodge.f', 'w', newline='').write(t.replace('\n', '\r'))
print('NewtonLodge.ns', len(t), 'bytes')
