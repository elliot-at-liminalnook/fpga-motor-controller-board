"""Run pinned programs without networking or access to the project outside named inputs."""
import os
from pathlib import Path
import subprocess
import sys
from provenance import DESIGN, HERE, OUT, verify


def runtime():
    venv = OUT / 'runtime'
    if not (venv / 'bin' / 'python3').exists():
        subprocess.run([sys.executable, '-I', '-B', '-m', 'venv', '--system-site-packages',
                        '--without-pip', str(venv)], check=True)
    base = f'lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages'
    if not (DESIGN / 'out' / 'geometry' / 'usr' / base / 'shapely').is_dir():
        raise RuntimeError('Source geometry_env.sh to verify and prepare Shapely')
    (venv / base / 'geometry.pth').write_text('/geo/usr/' + base + '\n')
    return venv


def launch(tool, command, work, *, board=None, mounts=None, env=None, timeout=1800,
           output=None, run_python=True, directory='/tool'):
    src = verify(tool)
    venv = runtime()
    work = Path(work).resolve()
    work.relative_to(OUT.resolve())
    if work == OUT.resolve() or work.is_relative_to((OUT/'src').resolve()):
        raise ValueError('Use a dedicated scratch directory')
    work.mkdir(parents=True, exist_ok=True)
    args = ['/usr/bin/bwrap', '--unshare-all', '--die-with-parent', '--new-session',
            '--cap-drop', 'ALL', '--clearenv', '--ro-bind', '/usr', '/usr',
            '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib', '/lib64',
            '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/bin', '/sbin',
            '--ro-bind', '/etc/fonts', '/etc/fonts',
            '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--dir', '/tmp/home',
            '--tmpfs', '/run', '--chdir', directory]
    ro = {'/tool': src, '/venv': venv, '/geo': DESIGN / 'out' / 'geometry',
          '/adapter': HERE, **(mounts or {})}
    if board is not None:
        ro['/input/RevB-H.kicad_pcb'] = board
    for dest, path in ro.items():
        args.extend(['--ro-bind', str(Path(path).resolve(strict=True)), dest])
    args.extend(['--bind', str(work), '/work'])
    variables = dict(HOME='/tmp/home', PATH='/venv/bin:/usr/bin', LANG='C.UTF-8', LC_ALL='C.UTF-8',
        KICAD_CLI='/usr/bin/kicad-cli', FAB_CHECK_RUNS='/work', LD_LIBRARY_PATH='/geo/usr/lib',
        OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMEXPR_NUM_THREADS='1',
        KICAD_DISABLE_SPACEMOUSE='1', KIPI_DIRECT_SOLVER='superlu', KIPI_SERIAL='1')
    for name, s in {**variables, **(env or {})}.items():
        args.extend(['--setenv', name, s])
    args += ['--']
    if run_python:
        args += ['/venv/bin/python3', '-I', '-B', '-u']
    args.extend(map(str, command))
    return subprocess.run(args, timeout=timeout, check=True, stdin=subprocess.DEVNULL,
                          stdout=output, stderr=subprocess.STDOUT, env={'PATH': '/usr/bin'})
