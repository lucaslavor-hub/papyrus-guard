set -eu
repo=${1:?supply path to vanilla villa checkout}
for t in up work next;do
 for f in src/InpaintSurface.cpp include/vc/core/util/InpaintSurface.hpp test/test_inpaint_surface.cpp;do
  file=volume-cartographer/core/$f
  mkdir -p "$t/$(dirname "$file")"
  cp "$repo/$file" "$t/$file"
 done
done
sha256sum -c baseline.sha256
(cd work; git apply --check ../villa-coarse-inpaint.patch && git apply ../villa-coarse-inpaint.patch)
(cd next; git apply --check ../guard-v2.patch && git apply ../guard-v2.patch)
d=${DEPS:-/usr}
lib=$d/lib/x86_64-linux-gnu
export LD_LIBRARY_PATH=$lib
cv=(-lopencv_core -lopencv_imgproc)
if [[ ! -e "$lib/libopencv_core.so" ]];then cv=(-l:libopencv_core.so.410 -l:libopencv_imgproc.so.410);fi
for t in up work next;do
 src=$t/volume-cartographer/core
 args=(-std=c++17 -O2 -I$src/include -I$d/include -I$d/include/eigen3 -I$d/include/opencv4)
 g++ "${args[@]}" -shared -fPIC $src/src/InpaintSurface.cpp -o $t/libvc_inpaint.so -Wl,-soname,libvc_inpaint.so -L$lib -lceres -lglog -lgflags "${cv[@]}"
 g++ "${args[@]}" ./bench/reference.cpp -o $t/solver -L$PWD/$t -lvc_inpaint -L$lib "${cv[@]}" -Wl,-rpath,$PWD/$t
done
g++ -std=c++17 -O1 -Inext/volume-cartographer/core/include -I$d/include -I$d/include/opencv4 next/volume-cartographer/core/test/test_inpaint_surface.cpp -L$PWD/next -lvc_inpaint -L$lib "${cv[@]}" -Wl,-rpath,$PWD/next -o test
./test
