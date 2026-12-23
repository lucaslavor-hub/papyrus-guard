#include "vc/core/util/InpaintSurface.hpp"
#include <cstdio>
#include <chrono>
#include <iostream>
int main(){
  cv::Mat_<cv::Vec3f> p(24,24);
  double total=0;int n=0;
  while(fread(p.data,24*24*12,1,stdin)==1){
    auto t=std::chrono::steady_clock::now();
    int filled=vc::core::util::inpaintSurfaceHolesKoiter(p);
    total+=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
    if(!filled) std::cerr<<"skip "<<n<<"\n";
    fwrite(p.data,24*24*12,1,stdout);
    if(++n%100==0)std::cerr<<n<<" "<<total<<"\n";
  }
  std::cerr<<"end "<<n<<" "<<total<<"\n";
}
