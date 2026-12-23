#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
d=${DEPS:-/usr}
lib=$d/lib/$(g++ -dumpmachine)
export LD_LIBRARY_PATH=$lib
mkdir -p competitor-src/vc/core/util
url=https://raw.githubusercontent.com/ScrollPrize/villa/2182494f6ac5222f10158f51f6797e8ea2388b5a/volume-cartographer/core
curl -fsSL "$url/src/InpaintSurface.cpp" -o competitor-src/pr.cpp
curl -fsSL "$url/include/vc/core/util/InpaintSurface.hpp" -o competitor-src/vc/core/util/InpaintSurface.hpp
(cd competitor-src && sha256sum -c ../competitor.sha256)
if [[ -e "$lib/libopencv_core.so" ]];then
 libs=(-lopencv_core -lopencv_imgproc)
else
 libs=(-l:libopencv_core.so.410 -l:libopencv_imgproc.so.410)
fi
g++ -std=c++17 -O3 -Icompetitor-src -I"$d/include" -I"$d/include/eigen3" -I"$d/include/opencv4" competitor.cpp competitor-src/pr.cpp -o competing -L"$lib" -lceres -lglog -lgflags "${libs[@]}"
