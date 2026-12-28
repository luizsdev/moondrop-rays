from verify import *
class Fault(Device):
 def __init__(self,nv,fail=0,mode='ff'):
  super().__init__(nv)
  self.fail=fail
  self.mode=mode
 def read_nv(self,c):
  a,n,p=c.r[10:13]
  previous=self.mem[p:p+n]
  super().read_nv(c)
  if self.reads!=self.fail:return
  if self.mode=='ff':self.mem[p:p+n]=ff[:n]
  elif self.mode=='short':self.mem[p+n-1]=previous[-1]
  elif self.mode=='silent':self.mem[p:p+n]=previous
  elif self.mode=='error':c.r[10]=1
  elif self.mode=='different':self.mem[p+5]^=1
  else:raise AssertionError(self.mode)
 def write_nv(self,c):
  assert self.reads>=3
  super().write_nv(c)
  if self.mode=='erase':self.nv=ff
  if self.mode=='torn':self.nv=self.nv[:200]+ff[200:]
