#include <IOKit/IOKitLib.h>
#include <IOKit/hid/IOHIDManager.h>
#include <stdio.h>
#include <string.h>
static unsigned char req[64]={75,128},buf[64];
static int ready;
static void receive(void *ctx, IOReturn r, void *s, IOHIDReportType t, uint32_t id, uint8_t *b, CFIndex n){
 if(r||id!=75||n!=64||memcmp(b,req,3)||(req[2]==9&&memcmp(b,req,6)))return;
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
 int cmds[]={15,9,9,9,9,9,9,9,9,35,3,15};
 for(int i=0;i<12;i++){
  req[2]=cmds[i];req[3]=cmds[i]==9?2:0;req[5]=cmds[i]==9?i-1:0;ready=0;
  r=IOHIDDeviceSetReport(d,kIOHIDReportTypeOutput,75,req,64);
  if(r){fprintf(stderr,"Query %x\n",r);return 3;}
  double end=CFAbsoluteTimeGetCurrent()+2;
  while(!ready&&CFAbsoluteTimeGetCurrent()<end)CFRunLoopRunInMode(kCFRunLoopDefaultMode,.02,true);
  if(!ready){fprintf(stderr,"Timeout %d\n",i);return 4;}
 }
 IOHIDDeviceClose(d,0);
}
