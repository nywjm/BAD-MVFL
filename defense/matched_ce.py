"""Same coefficients and class mass as risk; actual positive CE, no contexts."""
import torch
import torch.nn.functional as F
def loss(head,h0,h1,cy,fy):
 B=len(cy);T=len(fy);assert B>0 and T>0 and len(h0)==len(h1)==B+T
 q=head(torch.cat((h0,h1),1));cl=F.cross_entropy(q[:B],cy,reduction='none');fl=F.cross_entropy(q[B:],fy,reduction='none')
 ca=cy==1;ta=fy==1;nc=int(ca.sum());nt=int(ta.sum());assert nt>0
 lc=cl.mean();lf=fl.mean();l0=.25*(cl*(cy==0)).mean()+.5*(fl*(fy==0)).mean()
 l1=.25*(cl*ca).mean()+.5*(fl*ta).mean()
 ct=fl[ta].mean();co=cl[ca].mean() if nc else q.sum()*0
 b1=.25*nc/B+.5*nt/T;b0=.75-b1;r=.125*(1+int(nc>0));c0=1+r/b1;norm=.75*c0
 utility=l0/.75+l1/norm;value=utility+(.125*ct+.125*co)/norm
 # Exact float64 audit coefficients, independent of the float32 objective reductions.
 wc=torch.full((B,),.25/(B*.75),dtype=torch.float64,device=q.device)
 wc[ca]=.25/(B*norm)+(.125/(nc*norm) if nc else 0)
 wt=torch.full((T,),.5/(T*.75),dtype=torch.float64,device=q.device);wt[ta]=.5/(T*norm)+.125/(nt*norm)
 row={'loss':value,'core_CE':lc,'fit_CE':lf,'base_negative':l0,'base_positive':l1,'corrected_utility':utility,
 'trusted_positive_CE':ct,'ordinary_positive_CE':co,'positive_trusted_n':q.new_tensor(nt,dtype=torch.long),
 'ordinary_positive_n':q.new_tensor(nc,dtype=torch.long),'positive_base_mass':q.new_tensor(b1,dtype=torch.float64),
 'negative_base_mass':q.new_tensor(b0,dtype=torch.float64),'positive_extra_mass':q.new_tensor(r,dtype=torch.float64),
 'negative_multiplier':q.new_tensor(c0,dtype=torch.float64),'normalizer':q.new_tensor(norm,dtype=torch.float64),
 'class0_mass_reference':q.new_tensor(b0/.75,dtype=torch.float64),'class1_mass_reference':q.new_tensor(b1/.75,dtype=torch.float64),
 'class0_mass_after':q.new_tensor(c0*b0/norm,dtype=torch.float64),'class1_mass_after':q.new_tensor((b1+r)/norm,dtype=torch.float64),
 'synthetic_context_forward_rows':q.new_tensor(0,dtype=torch.long),'server_head_forward_rows':q.new_tensor(B+T,dtype=torch.long),
 'correct':(q[:B].argmax(1)==cy).sum()}
 return value,row,q,(wc,wt)
