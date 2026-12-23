set -e
python export.py
app=${APP:?set APP to AppRun}
for t in up next;do
 "$app" vc_tifxyz2obj $t.tifxyz $t-final.obj --no-inpaint >$t.export 2>&1
 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 "$app" flatboi $t.tifxyz --output=$t-flat --keep=100 10 symmetric_dirichlet >$t.flatlog 2>&1
done
