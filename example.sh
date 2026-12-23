set -eu
mkdir public.tifxyz
url=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc0009B/segments/20250919130642-auto_grown_20250919060642061/mesh/20250919130642-on-20250521125136-8.64um.tifxyz
for f in x.tif y.tif z.tif meta.json;do curl -fsSL --retry 2 "$url/$f" -o public.tifxyz/$f; done
