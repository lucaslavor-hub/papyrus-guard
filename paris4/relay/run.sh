set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=..
sha256sum -c ../meshes.sha256
head -2 pinned.sha256 | sha256sum -c -
python register.py
python relay.py
python extra_support.py
python evaluate_maps.py
python viewer.py
python verify.py
