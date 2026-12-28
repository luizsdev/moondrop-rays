#include <IOKit/IOKitLib.h>
#include <IOKit/hid/IOHIDManager.h>
#include <stdio.h>
#include <string.h>
static unsigned char req[64]={75,128},buf[64];
static int ready;
static void receive(void *ctx, IOReturn r, void *s, IOHIDReportType t, uint32_t id, uint8_t *b, CFIndex n){
 if(r||id!=75||n!=64||memcmp(b,req,3)||(req[2]==13&&memcmp(b,req,8)))return;
 for(int j=1;j<64;j++)printf("%02x",b[j]);
 puts("");ready=1;
}
int main(){

 io_iterator_t it;
 if(IOServiceGetMatchingServices(kIOMainPortDefault,IOServiceMatching("IOHIDDevice"),&it))return 1;
 io_service_t service;
 IOHIDDeviceRef d=NULL;
 while((service=IOIteratorNext(it))){
   CFStringRef keys[]={CFSTR("VendorID"),CFSTR("ProductID"),CFSTR("MaxOutputReportSize")};
   int ids[]={13784,283,64},v,i;
   for(i=0;i<3;i++){
     CFNumberRef k=IORegistryEntryCreateCFProperty(service,keys[i],NULL,0);
     if(!k||!CFNumberGetValue(k,kCFNumberIntType,&v)||v!=ids[i])break;
   }
   if(i==3){if(d)return 1;d=IOHIDDeviceCreate(NULL,service);}
   IOObjectRelease(service);
 }
 if(!d){puts("Rays not found");return 1;}
 IOReturn r=IOHIDDeviceOpen(d,0);
 if(r){fprintf(stderr,"Open %x\n",r);return 2;}
 IOHIDDeviceScheduleWithRunLoop(d,CFRunLoopGetCurrent(),kCFRunLoopDefaultMode);
 IOHIDDeviceRegisterInputReportCallback(d,buf,64,receive,NULL);
 for(int i=0;i<12;i++){
  unsigned addr=0x80000+(i==11?436:40*i);
  req[2]=13;req[3]=4;memcpy(req+4,&addr,4);ready=0;
  r=IOHIDDeviceSetReport(d,kIOHIDReportTypeOutput,75,req,64);
  if(r){fprintf(stderr,"Query %x\n",r);return 3;}
  double end=CFAbsoluteTimeGetCurrent()+2;
  while(!ready&&CFAbsoluteTimeGetCurrent()<end)CFRunLoopRunInMode(kCFRunLoopDefaultMode,.02,true);
  if(!ready){fprintf(stderr,"Timeout %d\n",i);return 4;}
 }
 IOHIDDeviceClose(d,0);
}
