"""Server API: received slots, active labels, public donors, own head only."""
import torch
import torch.nn.functional as F
from .binary import make_plan


def context_grid(head,core,source,anchors,donors,bounds):
    a=source[anchors];b=core[donors];n,m=donors.shape;parts=[];K=len(bounds)-1
    for changed in range(K):
        blocks=[]
        for k,(lo,hi) in enumerate(zip(bounds[:-1],bounds[1:])):
            blocks.append(b[:,:,lo:hi] if k==changed else a[:,None,lo:hi].expand(n,m,hi-lo))
        parts.append(torch.cat(blocks,2))
    mixed=torch.stack(parts,1).reshape(n*K*m,bounds[-1])
    q=head(mixed)
    return F.cross_entropy(q,torch.ones(len(q),device=q.device,dtype=torch.long),reduction='none').reshape(n,K,m)
def risk_loss(head,messages,cy,fy,plan,bounds):
    B=len(cy);z=torch.cat(messages,1);core,fit=z[:B],z[B:];q=head(z)
    lc=F.cross_entropy(q[:B],cy,reduction='none');lf=F.cross_entropy(q[B:],fy,reduction='none')
    l0=.25*(lc*(cy==0)).mean()+.5*(lf*(fy==0)).mean()
    l1=.25*(lc*(cy==1)).mean()+.5*(lf*(fy==1)).mean()
    tg=context_grid(head,core,fit,plan['ta'],plan['td'],bounds);rt=tg.amax(2).mean()
    if len(plan['ca']):
        og=context_grid(head,core,core,plan['ca'],plan['cd'],bounds);ro=og.amax(2).mean(1).mean()
    else:og=q.new_empty((0,len(messages),8));ro=q.sum()*0
    b1=.25*len(plan['ca'])/B+.5*len(plan['ta'])/len(fy);b0=.75-b1
    r=.125*(1+int(len(plan['ca'])>0));mult=1+r/b1;norm=.75*mult
    utility=l0/.75+l1/norm;value=utility+(.125*rt+.125*ro)/norm
    return value,dict(loss=value,core_CE=lc.mean(),fit_CE=lf.mean(),trusted_risk=rt,ordinary_risk=ro,
                     class0_mass_after=mult*b0/norm,class1_mass_after=(b1+r)/norm,
                     class0_mass_reference=b0/.75,class1_mass_reference=b1/.75),(q,tg,og)

def objective(head, messages, ordinary, trusted, seed, epoch, batch):
    """Replace one slot per direction. Each message contains ordinary then trusted rows."""
    if len(messages) not in (2, 4, 8):
        raise ValueError("Expected 2, 4 or 8 aligned parties")
    bounds = [0]
    for msg in messages:
        if msg.ndim != 2 or len(msg) != len(ordinary) + len(trusted) or not msg.shape[1]:
            raise ValueError("Expected one nonempty matrix per party, aligned by row")
        bounds.append(bounds[-1] + msg.shape[1])
    plan = make_plan(ordinary, trusted, seed, epoch, batch)
    return risk_loss(head, messages, ordinary, trusted, plan, bounds)
