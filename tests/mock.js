// Simulates the two HID devices in RAM. No browser or USB.
const uiMap={}, reports=[]
let correctVersion=false,badAck=false,userConfirm=false
globalThis.document={getElementById:id=>(uiMap[id]??={disabled:true})}
globalThis.confirm=()=>userConfirm
const originalTimer=globalThis.setTimeout
globalThis.setTimeout=(fn,t)=>originalTimer(fn,t===8000?8000:0)
class Mock {
 constructor(v,p,productName){this.vendorId=v;this.productId=p;this.productName=productName;this.collections=[{outputReports:[{reportId:75}]}]}
 async open(){}
 addEventListener(_,f){this.listener=f}
 removeEventListener(_,f){if(this.listener===f)this.listener=null}
 async sendReport(id,buf){
  reports.push(Buffer.from(buf))
  const b=new Uint8Array(buf.length)
  if(id===75){
   if(buf[0]===1)return
   b.set([128,12,0,48,46,correctVersion?54:55,0])
  }else{
   b.set(buf.slice(0,10));b[5]=2;b[7]=0
   new DataView(b.buffer).setUint32(10,require("node:zlib").crc32(b.slice(0,10)),true)
   if(badAck)b[10]^=1
  }
  this.listener({reportId:id,data:new DataView(b.buffer)})
 }
}
const simRays=new Mock(13784,283,'MOONDROP Rays'),simBoot=new Mock(1638,2184,'USB20')
Object.defineProperty(globalThis,'navigator',{value:{hid:{requestDevice:async ({filters:[f]})=>[f.vendorId===13784?simRays:simBoot]}}})
