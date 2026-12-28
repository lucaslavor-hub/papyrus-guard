"""Prepare a separate PHercParis4 TIFXYZ review folder from pinned mesh inputs."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('june', type=Path, help='Original June TIFXYZ directory')
    parser.add_argument('output', type=Path, help='New folder with an existing parent')
    parser.add_argument('--july', type=Path, help='Also require agreement with July TIFXYZ')
    parser.add_argument('--exclude', type=Path, help='Aligned protection mask TIFF')
    args = parser.parse_args()
    output = args.output.absolute()
    sources = {'20260623143441': args.june}
    if args.july:
        sources['20260701183126'] = args.july
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        parser.error('Provide a fresh output path in an existing directory')
    for folder in sources.values():
        if not folder.is_dir() or folder.resolve() in output.resolve().parents:
            parser.error('Use existing input directories and an external output')
    script = Path(__file__).resolve().with_name('apply_stripes.py')
    cmd = [sys.executable, str(script), str(output)]
    if args.july:
        cmd.append('--require-july')
    if args.exclude:
        cmd.extend(['--exclude', str(args.exclude.absolute())])
    with tempfile.TemporaryDirectory() as work:
        for name, folder in sources.items():
            (Path(work) / name).symlink_to(folder.resolve(), target_is_directory=True)
        env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
        result = subprocess.run(cmd, cwd=work, env=env)
        if result.returncode:
            raise SystemExit(result.returncode)
    print('Review copy:', output / 'proposal.tifxyz')
    print('Inspect changes.tif and rows.csv before any import.')


if __name__ == '__main__':
    main()
