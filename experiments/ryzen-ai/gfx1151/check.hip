// SPDX-License-Identifier: BUSL-1.1
// See the accompanying LICENSE for the complete terms.
#include "tela_hip/wmma.h"
#include <cstdio>
#include <random>
using namespace tela_hip::wmma;
#define HIP_OK(x) do {auto e=(x); if(e!=hipSuccess){std::fprintf(stderr,"%d %s\n",__LINE__,hipGetErrorString(e));return 2;}} while(0)
__global__ void check(const v2i* a,const v2i* b,int* y,int mode) {
  unsigned lane=threadIdx.x&31, r=lane%16, h=lane/16;
  v8i c;
  for(int j=0;j<8;j++) c[j]=int(8*h+j)-int(r);
  for(int t=0;t<16;t++){
    int idx=t*32+2*r+h;
    if(mode==0)c=mma_s8(a[idx],b[idx],c);
    else if(mode==1)c=mma_s8u8(a[idx],b[idx],c);
    else c=mma_u8s8(a[idx],b[idx],c);
  }
  for(int j=0;j<8;j++) y[16*(8*h+j)+r]=c[j];
}

using f8 = float __attribute__((ext_vector_type(8)));
using half8 = _Float16 __attribute__((ext_vector_type(8)));
using bf8 = __bf16 __attribute__((ext_vector_type(8)));
template<bool BF,class V>
__global__ void fpcheck(int *y) {
#if defined(__gfx1151__)
  unsigned lane=threadIdx.x&31, r=lane%16, h=lane/16;
  V a,b;
  f8 c;
  for(int j=0;j<8;j++){
    int k=int(h)*8+j;
    a[j]=float((int(r)*3+k*7)%17-8);
    b[j]=float((int(r)*5+k*11)%19-9);
    c[j]=float(k-int(r));
  }
  f8 v=float1151<BF>(a,b,c);
  for(int j=0;j<8;j++)y[16*(8*h+j)+r]=__float_as_int(v[j]);
#endif
}
int main(){
  std::mt19937 rng(42);
  unsigned char *a,*b;int *y;
  HIP_OK(hipMallocManaged(&a,4096));HIP_OK(hipMallocManaged(&b,4096));HIP_OK(hipMallocManaged(&y,1024));
  for(int mode=0;mode<3;mode++){
    for(int trial=0;trial<16;trial++){
      for(int i=0;i<4096;i++){a[i]=rng()&255;b[i]=rng()&255;}
      check<<<1,32>>>((v2i*)a,(v2i*)b,y,mode);
      HIP_OK(hipDeviceSynchronize());
      for(int i=0;i<16;i++)for(int j=0;j<16;j++){
        int ref=i-j;
        for(int t=0;t<16;t++)for(int k=0;k<16;k++){
          int x=a[t*256+i*16+k],z=b[t*256+j*16+k];
          ref+=(mode==2?x:int(int8_t(x)))*(mode==1?z:int(int8_t(z)));
        }
        if(y[16*i+j]!=ref){printf("FAIL %d %d %d %d %d\n",mode,i,j,y[16*i+j],ref);return 1;}
      }
    }
    printf("PASS mode %d 4096/4096\n",mode);
  }

  for(int bf=0;bf<2;bf++){
    if(bf) fpcheck<true,bf8><<<1,32>>>(y);
    else fpcheck<false,half8><<<1,32>>>(y);
    HIP_OK(hipDeviceSynchronize());
    for(int i=0;i<16;i++)for(int j=0;j<16;j++){
      int ref=i-j;
      for(int k=0;k<16;k++)ref+=((i*3+k*7)%17-8)*((j*5+k*11)%19-9);
      float z;std::memcpy(&z,y+16*i+j,4); if(i==0 && j<6)printf("i=%d j=%d z=%.10f ref=%d\n",i,j,z,ref); if(!(std::abs(z-ref)<0.0002f)){printf("FAIL FP %d %d %d %.9f %d\n",bf,i,j,z,ref);return 1;}
    }
    printf("PASS %s 256/256 integer-valued inputs\n",bf?"BF16":"FP16");
  }
}
