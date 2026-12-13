#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <simd/simd.h>
#include <chrono>
#include <vector>
#include <cstdio>
#include <algorithm>
using namespace simd;
struct Item {uint32_t start,count,era,rig;float4 center,ext;float4x4 matrix;};
struct Camera {float4 eye,right,up,front,sun,field,color,boat,ship;};
struct Frame {Camera c; float4 sx,sy,params;};
using clocktype=std::chrono::steady_clock;
int main(int argc,char**argv){@autoreleasepool{
 if(argc<5)return 1;
 int W=atoi(argv[1]),H=W*9/16,start=atoi(argv[2]),last=atoi(argv[3]),step=atoi(argv[4]);
 int AA=getenv("MSAA")?atoi(getenv("MSAA")):4;
 int S=getenv("SHADOW")?atoi(getenv("SHADOW")):4096;
 if(W<16||S<1||(AA!=1&&AA!=2&&AA!=4))return 1;
 if(argc==5&&(step<=0||start<0||start>=last||last>2880))return 1;
 auto startTime=clocktype::now();
 auto dev=MTLCreateSystemDefaultDevice();auto q=[dev newCommandQueue];
 auto load=[](NSString*path){auto d=[NSData dataWithContentsOfFile:path options:NSDataReadingMappedAlways error:nil];if(!d.length){NSLog(@"Missing %@",path);exit(2);}return d;};
 auto parts=load(@"work/park.batch");auto cameras=load(@"work/park.cam");
 const auto *item=(const Item*)parts.bytes;
 int count=parts.length/sizeof(Item);
 if(cameras.length!=2880*sizeof(Camera))return 2;
 id<MTLBuffer> vertices=nil;
 @autoreleasepool {auto data=load(@"work/park.geo");vertices=[dev newBufferWithBytes:data.bytes length:data.length options:MTLResourceStorageModeShared];}
 auto groups=[dev newBufferWithBytes:parts.bytes length:parts.length options:MTLResourceStorageModeShared];
 NSError*err=nil;
 auto src=[NSString stringWithContentsOfFile:@"src/light.metal" encoding:NSUTF8StringEncoding error:&err];
 auto lib=[dev newLibraryWithSource:src options:nil error:&err];if(!lib){NSLog(@"%@",err);return 3;}
 auto pipeline=[&](NSString*vs,NSString*fs,bool z,MTLPixelFormat fmt,int samples=1){
    auto p=[MTLRenderPipelineDescriptor new];p.vertexFunction=[lib newFunctionWithName:vs];p.rasterSampleCount=samples;
    if(fs){p.fragmentFunction=[lib newFunctionWithName:fs];p.colorAttachments[0].pixelFormat=fmt;}
    if(z)p.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
    NSError* e=nil;auto ps=[dev newRenderPipelineStateWithDescriptor:p error:&e];if(!ps){NSLog(@"%@",e);exit(4);}return ps;};
 constexpr auto HDR=MTLPixelFormatRGBA16Float,DEP=MTLPixelFormatDepth32Float;
 auto shadow=pipeline(@"shadeV",nil,true,MTLPixelFormatInvalid);
 auto mirror=pipeline(@"worldV",@"mirrorF",true,HDR);
 auto regular=pipeline(@"worldV",@"worldF",true,HDR,AA);
 auto finish=pipeline(@"screenV",@"screenF",false,MTLPixelFormatBGRA8Unorm);
 auto tex=[&](int w,int h,MTLPixelFormat f,bool shared=false,int samples=1){
    auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:f width:w height:h mipmapped:NO];
    d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;d.storageMode=shared?MTLStorageModeShared:MTLStorageModePrivate;
    if(samples>1){d.storageMode=MTLStorageModeMemoryless;d.usage=MTLTextureUsageRenderTarget;d.textureType=MTLTextureType2DMultisample;d.sampleCount=samples;}
    auto tx=[dev newTextureWithDescriptor:d];if(!tx)exit(12);return tx;};
 int R=W*2/3,RH=H*2/3;
 auto sunmap=tex(S,S,DEP),water=tex(R,RH,HDR),wDepth=tex(R,RH,DEP),cBuf=tex(W,H,HDR),zBuf=tex(W,H,DEP);
 auto cAA=AA>1?tex(W,H,HDR,false,AA):cBuf,zAA=AA>1?tex(W,H,DEP,false,AA):zBuf;
 auto ds=[MTLDepthStencilDescriptor new];ds.depthWriteEnabled=YES;
 ds.depthCompareFunction=MTLCompareFunctionLess;auto ortho=[dev newDepthStencilStateWithDescriptor:ds];
 ds.depthCompareFunction=MTLCompareFunctionGreater;auto cam=[dev newDepthStencilStateWithDescriptor:ds];
 int row=W*4;
 id<MTLBuffer> output[2];id<MTLTexture> pix[2];id<MTLCommandBuffer> queued[2]={nil,nil};
 auto pixelDesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm width:W height:H mipmapped:NO];pixelDesc.storageMode=MTLStorageModeShared;pixelDesc.usage=MTLTextureUsageRenderTarget;
 for(int i=0;i<2;i++){output[i]=[dev newBufferWithLength:row*H options:MTLResourceStorageModeShared];pix[i]=[output[i] newTextureWithDescriptor:pixelDesc offset:0 bytesPerRow:row];if(!pix[i])return 6;}
 auto send=[&](int i){
   if(!queued[i])return;[queued[i] waitUntilCompleted];
   if(queued[i].error){NSLog(@"%@",queued[i].error);exit(7);}
   if(fwrite(output[i].contents,1,row*H,stdout)!=row*H)exit(8);queued[i]=nil;
 };
 std::vector<int> frames;
 if(argc>5){for(char*t=strtok(argv[5],",");t;t=strtok(nullptr,","))frames.push_back(atoi(t));}
 else for(int i=start;i<last;i+=step)frames.push_back(i);
 int n=0,prev=-1;
 for(int fr:frames)@autoreleasepool{
    if(fr<0||fr>=2880){fprintf(stderr,"Frame outside 0..2879: %d\n",fr);return 1;}
   auto c=((Camera*)cameras.bytes)[fr];int idx=int(c.sun.w);float t=c.front.w;
    int parity=n%2;send(parity);
    auto cmd=[q commandBuffer];
    auto direction=normalize(c.sun.xyz);
    c.sun.xyz=direction;
    float3 x=normalize(cross(float3{0,0,1},direction)),y=cross(direction,x);
    bool ruins=t>=98;
    float tanx=18.f/c.eye.w;
    Frame f0={c,make_float4(x,0),make_float4(y,0),float4{float(W),float(H),float(S),0}};
    for(int k=0;k<4;k++){
      bool sh=k==0,mir=k==1,world=k==2,post=k==3;
      if(sh&&idx==prev)continue;
      if(mir&&(idx==10||idx==16))continue;
      Frame f=f0;
      if(mir){
         float level=(idx>=12&&idx<=14)?2.005f:0.f;
         f.c.eye.z=2*level-f.c.eye.z;f.c.right.z*=-1;f.c.up.z*=-1;f.c.front.z*=-1;
         f.params.w=1+level;f.c.eye.w*=.87f;
      }
      auto rp=[MTLRenderPassDescriptor renderPassDescriptor];
      if(!post){
          auto z=rp.depthAttachment;z.texture=sh?sunmap:mir?wDepth:zAA;z.clearDepth=sh?1:0;
          z.loadAction=MTLLoadActionClear;z.storeAction=mir?MTLStoreActionDontCare:MTLStoreActionStore;
          if(AA>1&&world){z.resolveTexture=zBuf;z.storeAction=MTLStoreActionMultisampleResolve;z.depthResolveFilter=MTLMultisampleDepthResolveFilterMax;}
      }
      if(!sh){
          auto b=rp.colorAttachments[0];b.texture=mir?water:world?cAA:pix[parity];b.clearColor=MTLClearColorMake(0,0,0,0);
          b.loadAction=post?MTLLoadActionDontCare:MTLLoadActionClear;b.storeAction=MTLStoreActionStore;
          if(AA>1&&world){b.resolveTexture=cBuf;b.storeAction=MTLStoreActionMultisampleResolve;}
      }
      auto e=[cmd renderCommandEncoderWithDescriptor:rp];
      [e setRenderPipelineState:sh?shadow:mir?mirror:world?regular:finish];
      if(!sh){[e setFragmentBytes:&f length:sizeof(f) atIndex:0];[e setFragmentTexture:post?cBuf:sunmap atIndex:0];}
      if(post){
        [e setFragmentTexture:zBuf atIndex:1];[e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
      }else{
        [e setDepthStencilState:sh?ortho:cam];
        [e setVertexBuffer:vertices offset:0 atIndex:0];[e setVertexBuffer:groups offset:0 atIndex:1];
        [e setVertexBytes:&f length:sizeof(f) atIndex:2];if(world)[e setFragmentTexture:water atIndex:1];
        float3 right=f.c.right.xyz, up=f.c.up.xyz,front=f.c.front.xyz;
        for(int i=0;i<count;i++){
            auto &o=item[i];int flag=int(o.center.w);
            if(o.era&&o.era!=(ruins?2:1))continue;
            if(sh&&(flag||o.rig))continue;
            if(mir&&(flag==1||(!o.rig&&o.center.z+o.ext.z<f.params.w-1.f)))continue;
            float3 mid=o.center.xyz,ext=o.ext.xyz+.23f;
            if(o.rig)mid+=o.rig==1?c.boat.xyz:c.ship.xyz;
            if(sh){
              float3 d=mid-c.field.xyz;
              if(fabs(dot(d,x))>c.field.w*.5+dot(ext,simd_abs(x))||fabs(dot(d,y))>c.field.w*.5+dot(ext,simd_abs(y)))continue;
            }else{
              float3 d=mid-f.c.eye.xyz;
              float z=dot(front,d)+dot(ext,simd_abs(front));
              if(z<.045f||fabs(dot(d,right))>z*(mir?tanx/.87f:tanx)+dot(ext,simd_abs(right))||
                fabs(dot(d,up))>z*(mir?tanx/.87f:tanx)*.5625+dot(ext,simd_abs(up)))continue;
            }
            [e drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:o.start vertexCount:o.count instanceCount:1 baseInstance:i];
        }
      }
      [e endEncoding];
    }
    [cmd commit];queued[parity]=cmd;
    prev=idx;n++;
    if(n==1||n%48==0||n==frames.size()){
        float elapsed=std::chrono::duration<float>(clocktype::now()-startTime).count();
        fprintf(stderr,"Frame %04d | %d of %lu | %.2fs | %.2f fps | Metal %.0f MiB\n",fr,n,frames.size(),elapsed,n/elapsed,dev.currentAllocatedSize/1048576.);
    }
 }
 send(n%2);send(1-n%2);
}}
