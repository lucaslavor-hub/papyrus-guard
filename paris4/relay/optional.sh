set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=..
sha256sum -c pinned.sha256
python prototype_lines.py 20260623143441.jpg 20260623143441 --ds 4 --mode phase
python lines.py
python combined.py
python shifted.py
python strict.py
python fixed.py
