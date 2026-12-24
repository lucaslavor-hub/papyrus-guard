set -eu
root=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHercParis4/segments
for seg in 20260623143441 20260701183126; do
 mkdir "$seg"
 for f in meta.json x.tif y.tif z.tif; do
  curl --retry 2 -fsSL "$root/$seg-w038-045/mesh/$seg-on-20260411134726-2.4um.tifxyz/$f" -o "$seg/$f"
 done
done
sha256sum -c meshes.sha256
