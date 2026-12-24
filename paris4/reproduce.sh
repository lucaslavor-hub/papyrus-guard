set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c meshes.sha256
# Download separately. Inspect this revision before executing the benchmark.
echo '41817f2f5259e182c6f46f77b0f67aab78e0deab9ffac417aeae89d0e24f1e15  stripe_repair.py' | sha256sum -c -
python checkpr.py
python safe.py
python locate.py
python july.py
python summary.py
python negatives.py
python panel.py
python ct43.py
sha256sum -c ct.sha256
python figure.py
