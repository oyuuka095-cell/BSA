import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import zipfile
p=Path('exp02_figures')
x=np.array([1,2,5,10,20,30])
a=np.array([[1,2,5,10,20,30],[1.0038,2.005,5.0031,10.0069,20.008,30.0044]])
sd=np.array([[0]*6,[24.4842,17.3575,10.7654,5.8795,17.8094,13.1271]])
c=np.array([[100.2778,100,101.3889,100,100,100],[99.7222,100,100,100,100,100]])
ch=np.array([[5.0145,
    4.9855,
    5,
    10,
    20,
    30],
    [5.018,
    5.0126,
    5.0026,
    10.0074,
    20.0103,
    30.0057]])
rep=np.array([[80.1681,60.452,0,0,0,0],[80.3376,59.887,0,0,0,0]])
r=np.array([[2.9148,
    2.9245,
    2.9892,
    3.1054,
    3.0537,
    3.0879],
    [2.9203,
    2.9172,
    2.9852,
    3.0592,
    3.0864,
    3.1113]])
bw=np.array([[42.587498,
    21.611703,
    9.228422,
    4.915790,
    2.828281,
    2.153300],
    [254.131401,
    185.724377,
    146.500555,
    133.228500,
    127.062872,
    124.736885]])
bs=np.array([[.155234,
    .007226,
    .238114,
    .000538,
    .000518,
    .035887],
    [6.158680,
    .294959,
    .454886,
    .029451,
    .172383,
    .240826]])
pps=np.array([[30.996655,
    15.966093,
    7.096024,
    3.991385,
    2.494955,
    2.023737],
    [28.679492,
    17.158110,
    10.167225,
    7.475527,
    7.010791,
    6.273544]])
loss=np.array([[.0026666667,
    .0213333333,
    .0053334756],
    [0,
    0,
    0],
    [0,
    0,
    0],
    [0,
    0,
    0],
    [0,
    0,
    0],
    [0,
    0,
    .0053333333]])
jitter=np.array([[.831035,
    1.512758,
    .871623],
    [.528331,
    .110590,
    .769327],
    [1.776292,
    .238755,
    .414463],
    [.133853,
    .175055,
    .378239],
    [.961304,
    1.276843,
    .175915],
    [1.377416,
    .625528,
    .818312]])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#25344a','xtick.color':'#25344a','ytick.color':'#25344a','axes.titleweight':'bold','figure.facecolor':'white','axes.facecolor':'white'})
colors=['#2563a6','#d95f25']
def plot(n,name,ylabel,ys,ref=None,bar=False,err=None,foot='Gi2 RX • mean of three runs per interval',labels=['SNMP','MDT']):
    fig,ax=plt.subplots(figsize=(8.5,4.7))
    z=np.arange(6)
    for i,y in enumerate(ys):
        if bar: ax.bar(z+(i-(len(ys)-1)/2)*.33,y,.32,label=labels[i],color=colors[i%2])
        else: ax.errorbar(z,y,yerr=None if err is None else err[i],marker=['o','s'][i%2],linestyle=['-','--'][i%2],color=colors[i%2],label=labels[i],capsize=3,lw=1.8)
    if ref is not None: ax.plot(z,ref,color='#64748b',ls=':',label='Reference',lw=1.5)
    ax.set_xticks(z,x);ax.set_xlabel('Configured sampling interval (s)');ax.set_ylabel(ylabel);ax.set_title(name,loc='left',pad=14)
    ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.legend(frameon=False,ncol=3,loc='best')
    fig.text(.12,.025,foot,fontsize=9,color='#475569');fig.tight_layout(rect=[0,.06,1,1])
    fig.savefig(p/f'exp02_{n:02d}.png',dpi=300,bbox_inches='tight',facecolor='white');plt.close(fig)
plot(1,'Configured vs. actual sampling interval','Actual interval (s)',a,x)
plot(2,'Stored timestamp timing variation','Mean within-run SD (ms)',sd,bar=True,foot='Gi2 RX • stored timestamps; zero SNMP SD does not imply zero network jitter')
plot(3,'Nominal data completeness','Completeness (%)',c,np.full(6,100),foot='Gi2 RX • nominal expected count = 120 / interval; boundary effects may exceed 100%')
plot(4,'Observed counter change interval','Observed change interval (s)',ch,x)
plot(5,'Unchanged consecutive counter values','Unchanged pairs (%)',rep,bar=True)
plot(6,'Interface throughput comparison','Weighted rate (Mbps)',r,np.full(6,3),foot='Gi2 RX • reference is UDP offered payload load, not interface byte rate')
plot(7,'Relative difference between mean rates','Absolute difference / SNMP (%)',[abs(r[1]-r[0])/r[0]*100],np.ones(6),labels=['Relative difference'])
plot(8,'Monitoring bandwidth','Bandwidth (kbps)',bw,err=bs,foot='Port-based total monitoring traffic • mean ± sample SD; includes resource telemetry')
plot(9,'Monitoring packet rate','Packets per second',pps,foot='Port-based total monitoring traffic • mean of three runs')
plot(10,'Implied frame size','Ratio of mean bandwidth to mean packet rate (bytes)',bw*1000/8/pps,foot='Derived ratio of aggregate means; not the mean of individual run frame sizes')
plot(11,'UDP packet loss','Packet loss (%)',[loss.mean(axis=1)],err=[loss.std(axis=1,ddof=1)],labels=['Mean ± SD'],foot='iperf3 • three runs per interval; error bars show sample SD')
plot(12,'UDP jitter','Jitter (ms)',[jitter.mean(axis=1)],err=[jitter.std(axis=1,ddof=1)],labels=['Mean ± SD'],foot='iperf3 • three runs per interval; error bars show sample SD')
with zipfile.ZipFile('EXP-02_figures.zip','w',zipfile.ZIP_DEFLATED) as f:
    for v in sorted(p.glob('*.png')): f.write(v,v.name)
print('12 figures:',Path('EXP-02_figures.zip').stat().st_size)
