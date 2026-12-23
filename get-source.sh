#!/usr/bin/env bash
set -eu
root=reference/volume-cartographer/core
mkdir -p "$root"/{src,include/vc/core/util,test}
base=https://raw.githubusercontent.com/ScrollPrize/villa/adbc99aab32a9b3c960b4da54c25d2ccc8247433/volume-cartographer/core
for f in src/InpaintSurface.cpp include/vc/core/util/InpaintSurface.hpp; do
 curl -fsSL --retry 2 "$base/$f" -o "$root/$f"
done
curl -fsSL --retry 2 -H 'Accept: application/vnd.github.raw+json' https://api.github.com/repos/ScrollPrize/villa/git/blobs/cf297de1722035247c633ccee10e3dda766f91c9 -o "$root/test/test_inpaint_surface.cpp"
sed 's|  up/|  reference/|' baseline.sha256 | sha256sum -c -
