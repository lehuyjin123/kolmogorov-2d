#include <cuda_runtime.h>
#include <cstdio>
#include <cstdlib>
int cmp(const void *a,const void *b){
    double x=*(const double*)a, y=*(const double*)b;
    return (x>y)-(x<y);
}
#define OK(x) do { auto e=(x); if(e!=cudaSuccess){fprintf(stderr,"%s\n",cudaGetErrorString(e));return 1;} }while(0)
constexpr int N=32,P=65,W=65,B=200000;
__constant__ unsigned short table[2*P*W];
__device__ unsigned long long mix(unsigned long long x) {
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
__global__ void sample(double *out) {
    int b=blockIdx.x*blockDim.x+threadIdx.x;
    if(b>B) return;
    unsigned char weight[N]={};
    for(int i=0;i<N;i++){
        unsigned long long k=2026121300ULL+(unsigned long long)b*N+i;
        int id=b==0?i:int(mix(k+0x9e3779b97f4a7c15ULL)>>59);
        weight[id]++;
    }
    double diff=0;
    for(int m=0;m<2;m++){
        double total=0; int hits=0;
        for(int h=0;h<P;h++){
            const unsigned short* row=table+(m*P+h)*W;
            int copies=weight[row[0]];
            if(!copies)continue;
            int pos=0, count=0;
            #pragma unroll
            for(int k=0;k<N;k++){
                pos+=weight[k]*row[k+1];
                count+=weight[k]*row[k+N+1];
            }
            hits+=copies;
            total+=double(pos)*copies/count;
        }
        diff+=(m?1.0:-1.0)*total/hits;
    }
    out[b]=diff;
}
int main(int argc,char**argv){
    if(argc!=3)return 2;
    int dev=atoi(argv[1]); OK(cudaSetDevice(dev));
    cudaDeviceProp p;OK(cudaGetDeviceProperties(&p,dev));
    FILE *f=fopen(argv[2],"rb"); unsigned short h[2*P*W];
    if(!f||fread(h,sizeof(h),1,f)!=1)return 3;
    fclose(f);OK(cudaMemcpyToSymbol(table,h,sizeof(h)));
    double *gpu; OK(cudaMalloc(&gpu,sizeof(double)*(B+1)));
    sample<<<(B+128)/128,128>>>(gpu);OK(cudaGetLastError());
    static double vals[B+1];
    OK(cudaMemcpy(vals,gpu,(B+1)*sizeof(double),cudaMemcpyDeviceToHost));OK(cudaFree(gpu));
    for(auto x:vals)if(!(x>=-1 && x<=1))return 4;
    qsort(vals+1,B,sizeof(double),cmp);
    printf("%d,%s,%s,%d,%.12f,%.12f,%.12f\n",dev,p.name,argv[2],B,vals[0],vals[B/40],vals[B-B/40]);
    return 0;
}
