// Batched periodic vorticity solver. h=0.02, N=64, positive x half-spectrum.
#include <cstdio>
#include <cstdlib>
#include <cufft.h>
#include <cuda_runtime.h>
#define GPU(x) do{auto err=(x);if(err!=cudaSuccess){fprintf(stderr,"CUDA line %d: %s\n",__LINE__,cudaGetErrorString(err));exit(2);}}while(0)
#define FFT(x) do{auto err=(x);if(err!=CUFFT_SUCCESS){fprintf(stderr,"cuFFT line %d: %d\n",__LINE__,int(err));exit(3);}}while(0)
typedef double2 Z;
const int n=64, w=33, k=n*w, r=n*n;
const double h=.02, nu=.025;
__device__ inline Z add(Z a,Z b){return {a.x+b.x,a.y+b.y};}
__device__ inline Z mul(double c,Z b){return {c*b.x,c*b.y};}
__device__ inline Z im(double c,Z b){return {-c*b.y,c*b.x};}
__device__ inline int ky(int j){return j<n/2?j:j-n;}
__global__ void init(double eps, double *lam,double *half){
    int j=blockIdx.x*blockDim.x+threadIdx.x;if(j>=k)return;
    int x=j%w,y=abs(ky(j/w));
    lam[j]=x==0&&(y==4||y==5)?-(y==4?1.:eps)/(2*y*nu*sqrt(1.+eps*eps)):0.;
    half[j]=exp(-.5*nu*(x*x+y*y)*h);
}
__global__ void fields(int size,const Z *a,Z *fft){
    int i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=size)return;
    int x=i%w,y=ky((i%k)/w); double f=1./max(1,x*x+y*y); Z z=a[i];
    fft[i]=z;fft[size+i]=im(y*f,z);fft[2*size+i]=im(-x*f,z);
}
__global__ void prod(int size,double *a){
    int i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=size)return;
    a[size+i]*=a[i];a[2*size+i]*=a[i];
}
__global__ void step(int size,int stage,const double *lam,const double *half,Z *a,Z *trial,Z *f,Z *g,const Z *flux){
    int i=blockIdx.x*blockDim.x+threadIdx.x;if(i>=size)return;
    int j=i%k,x=j%w,y=ky(j/w);
    Z q={0.,0.};
    if(3*max(x,abs(y))<n)q=im(-1./r,add(mul(x,flux[i]),mul(y,flux[size+i])));
    double e=half[j],d=e*e;
    Z z=a[i];z.x-=lam[j];
    Z v;
    if(stage==0){
        f[i]=q;v=mul(e,add(z,mul(h/2,q)));
    }else if(stage==1){
        g[i]=q;v=add(mul(d,add(z,mul(-h,f[i]))),mul(2*h*e,q));
    }else{
        v=add(mul(d,add(z,mul(h/6,f[i]))),add(mul(2*h*e/3,g[i]),mul(h/6,q)));
    }
    v.x+=lam[j];
    if(stage==2)a[i]=v;else trial[i]=v;
}
__global__ void record(const Z *a,const double *lam,double *out){
    __shared__ double sd[256],se[256],sp[256];
    int t=threadIdx.x;double D=0.,E=0.,P=0.;
    a+=blockIdx.x*k;
    for(int j=t;j<k;j+=256){
        int x=j%w,y=ky(j/w); double wt=x?2.:1.;
        Z z=a[j];double p=(z.x*z.x+z.y*z.y)*wt;
        D+=nu*p; E+=.5*p/max(1,x*x+y*y);P+=nu*wt*z.x*lam[j];
    }
    sd[t]=D;se[t]=E;sp[t]=P;__syncthreads();
    for(int m=128;m;m>>=1){
        if(t<m){sd[t]+=sd[t+m];se[t]+=se[t+m];sp[t]+=sp[t+m];}
        __syncthreads();
    }
    if(!t){out+=4*blockIdx.x;out[0]=sd[0];out[1]=hypot(a[1].x,a[1].y);out[2]=se[0];out[3]=sp[0];}
}
template<class T>T* alloc(size_t len){T *p;GPU(cudaMalloc(&p,len*sizeof(T)));return p;}
int main(int argc,char**argv){
    if(argc!=8)return 1;
    int device=atoi(argv[1]),batch=atoi(argv[2]),burn=atoi(argv[4]),duration=atoi(argv[5]);
    if(batch<1||batch>128||burn<0||duration<1||duration>500)return 1;
    double eps=atof(argv[3]);
    GPU(cudaSetDevice(device));cudaDeviceProp prop;GPU(cudaGetDeviceProperties(&prop,device));
    int K=batch*k,R=batch*r;
    Z *a=alloc<Z>(K),*trial=alloc<Z>(K),*f=alloc<Z>(K),*g=alloc<Z>(K),*spec=alloc<Z>(3*K);
    double *lam=alloc<double>(k),*half=alloc<double>(k),*space=alloc<double>(3*R);
    int count=batch*(duration*10+1)*4;
    double *out=alloc<double>(count);
    Z *start=new Z[K];FILE *in=fopen(argv[6],"rb");
    if(!in||fread(start,sizeof(Z),K,in)!=K)return 4;
    fclose(in);GPU(cudaMemcpy(a,start,K*sizeof(Z),cudaMemcpyHostToDevice));
    init<<<(k+255)/256,256>>>(eps,lam,half);
    int dims[2]={n,n};cufftHandle inv,fw;
    FFT(cufftPlanMany(&inv,2,dims,NULL,1,k,NULL,1,r,CUFFT_Z2D,3*batch));
    FFT(cufftPlanMany(&fw,2,dims,NULL,1,r,NULL,1,k,CUFFT_D2Z,2*batch));
    cudaEvent_t t0,t1;GPU(cudaEventCreate(&t0));GPU(cudaEventCreate(&t1));GPU(cudaEventRecord(t0));
    for(int i=-burn*50;i<=duration*50;i++){
        if(i>=0 && i%5==0)record<<<batch,256>>>(a,lam,out+(i/5)*batch*4);
        if(i==duration*50)break;
        for(int st=0;st<3;st++){
            fields<<<(K+255)/256,256>>>(K,st?trial:a,spec);
            FFT(cufftExecZ2D(inv,spec,space));
            prod<<<(R+255)/256,256>>>(R,space);
            FFT(cufftExecD2Z(fw,space+R,spec));
            step<<<(K+255)/256,256>>>(K,st,lam,half,a,trial,f,g,spec);
        }
    }
    GPU(cudaEventRecord(t1));GPU(cudaEventSynchronize(t1));float ms;GPU(cudaEventElapsedTime(&ms,t0,t1));
    double *result=new double[count];GPU(cudaMemcpy(result,out,sizeof(double)*count,cudaMemcpyDeviceToHost));
    FILE *fo=fopen(argv[7],"wb");if(!fo||fwrite(result,sizeof(double),count,fo)!=count)return 5;
    fclose(fo);printf("%d %s %d %g %.3fs\n",device,prop.name,batch,eps,ms/1000.);
    return 0;
}
