#!/usr/bin/env python3
"""Generate the published PyFFA FD16 lattice and run native OPALX COF.

Source: acphymeow/PyFFA commit 2cca56b5, examples/config_Bmap.py.
The logistic product is represented exactly by a normalized linear Enge.
No parameters are adjusted to match the paper's tunes.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
R0, MASS, K = 12., .9382720813, 7.630003
SPIRAL = math.radians(49.973388)
CELL = 22.5
WIDTHS = (5.625, 5.9083, 2.38755, 2.95415, 5.625)
FRINGE = 1.17


def lattice():
    lines = ['// PyFFA config_Bmap.py; exact logistic-product normalization.']
    segments = []
    normalization = 1 / (-math.expm1(-16 / FRINGE))
    for cell in range(16):
        cursor = cell * CELL
        for i, (width, field) in enumerate(zip(WIDTHS, (0., 1.65, 0., -1.65*.465074, 0.))):
            name = f'C{cell:02d}_{i}'
            length = R0 * math.radians(width)
            if field:
                lines.append(f'{name}_END: ENGE, LENGTH={length:.17g}, '
                             f'FRINGE_LENGTH={length*FRINGE/16:.17g}, COEFFICIENTS={{0,1}};')
                model = f'END_FIELD_MODEL={name}_END'
            else:
                model = f'L={length:.17g}, FRINGE_LENGTH=0.01'
            phi = math.radians(cursor)
            lines.append(f'{name}: SCALINGFFAMAGNET, {model}, R0={R0}, '
                         f'B0={field*normalization:.17g}, FIELD_INDEX={K}, '
                         f'TAN_DELTA={math.tan(SPIRAL):.17g}, MAX_Y_POWER=2, '
                         'RADIAL_NEG_EXTENT=2, RADIAL_POS_EXTENT=2, HEIGHT=0.5, '
                         f'AZIMUTHAL_EXTENT={R0*math.radians(CELL):.17g}, '
                         f'X={R0*(math.cos(phi)-1):.17g}, Y=0, Z={R0*math.sin(phi):.17g}, '
                         f'THETA={-phi:.17g}, PHI=0, PSI=0;')
            segments.append(name)
            cursor += width
    return lines + ['PRAB_RING: RING=(' + ','.join(segments) + ');']


def prepare(folder, energy=300., dt=5e-11, fd=1e-6, initial=None, integrator='DOP853'):
    folder.mkdir(parents=True, exist_ok=False)
    momentum = math.sqrt(energy*.001*(energy*.001+2*MASS))
    bg = momentum/MASS
    # Mean radius from the paper's injection circumference; a seed, not a constraint.
    radius = 71.53/(2*math.pi)*(momentum/math.sqrt(.3*(.3+2*MASS)))**(1/(K+1))
    initial = initial if initial is not None else (radius-R0, 0., 0., 0.)
    lines = ['OPTION, ECHO=FALSE, ENABLEHDF5=FALSE, ENABLELINEARTRANSFERMAPS=FALSE, '
             'PSDUMPFREQ=0, STATDUMPFREQ=100, REPARTFREQ=0, VERSION=10900;']
    lines += lattice()
    lines += ['DIST: DISTRIBUTION, TYPE=GAUSS, NPARTDIST=8, '
              'SIGMAX=0, SIGMAY=0, SIGMAZ=0, SIGMAPX=0, SIGMAPY=0, SIGMAPZ=0;',
              'SOURCE: EMISSIONSOURCE, DISTRIBUTION=DIST;',
              'SOURCES: EMISSIONSOURCELIST=(SOURCE);',
              f'BEAM1: BEAM, PARTICLE=PROTON, MASS={MASS}, PC={momentum:.17g}, '
              'NALLOC=8, SOURCES=SOURCES, BCHARGE=1e-15, CHARGE=1;',
              f'ORBIT: COF, LINE=PRAB_RING, BEAM=BEAM1, DT={dt:.17g}, '
              f'TIMEINTEGRATOR="{integrator}", MAXPATH=100, MAXSTEPS=200000, '
              f'X={initial[0]:.17g}, PX={initial[1]:.17g}, Y={initial[2]:.17g}, PY={initial[3]:.17g}, '
              f'FDSTEP={{{fd:.17g},{fd*bg:.17g},{fd:.17g},{fd*bg:.17g}}}, '
              f'SCALES={{1,{bg:.17g},1,{bg:.17g}}}, XTOL=1e-10, PTOL=1e-11, '
              'MAXIT=20, OUTPUT="orbit.json";', 'STOP;']
    (folder/'prab.in').write_text('\n'.join(lines)+'\n')


def run(folder, executable, ranks):
    env = dict(os.environ, OMP_NUM_THREADS='1', OMP_PROC_BIND='false')
    with (folder/'run.log').open('w') as stream:
        subprocess.run(['mpiexec','--host','localhost:4','--map-by','slot','--bind-to','none',
                        '-n',str(ranks),str(executable),'--info','1','prab.in'],
                       cwd=folder, env=env, stdout=stream, stderr=subprocess.STDOUT,
                       check=True, timeout=1200)
    result = json.loads((folder/'orbit.json').read_text())
    assert result['converged'] and result['stability']=='STABLE'
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--energy', type=float, default=300.)
    p.add_argument('--dt', type=float, default=5e-11)
    p.add_argument('--fd', type=float, default=1e-6)
    p.add_argument('--ranks', type=int, default=1)
    p.add_argument('--integrator', choices=['RK4','DOP853'], default='DOP853')
    p.add_argument('--initial', type=float, nargs=4)
    p.add_argument('--executable', type=Path, default=ROOT/'build_openmp/bin/opalx')
    a = p.parse_args()
    folder = a.output.resolve()
    prepare(folder, a.energy, a.dt, a.fd, a.initial, a.integrator)
    run(folder, a.executable.resolve(), a.ranks)
