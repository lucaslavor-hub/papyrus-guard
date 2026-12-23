#include "vc/core/util/InpaintSurface.hpp"
#include <cstdio>
#include <chrono>
#include <iostream>
int main(int argc, char **argv) {
  int h = std::stoi(argv[1]), w = std::stoi(argv[2]);
  cv::Mat_<cv::Vec3f> p(h, w);
  double total = 0;
  int n = 0;
  while (fread(p.data, h * w * 12, 1, stdin) == 1) {
    auto t = std::chrono::steady_clock::now();
    int filled = vc::core::util::inpaintSurfaceHoles(p);
    total += std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count();
    if (!filled)
      return 2;
    fwrite(p.data, h * w * 12, 1, stdout);
    if (++n % 100 == 0)
      std::cerr << n << " " << total << "\n";
  }
  std::cerr << "end " << n << " " << total << "\n";
}
