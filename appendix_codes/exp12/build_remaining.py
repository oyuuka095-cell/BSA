from pathlib import Path
import csv, io, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
def read(n):
    with (root/'data'/f'{n}.csv').open() as f:
        return list(csv.DictReader(f))
base=read('baseline')
through=read('throughput')
desc=read('descriptive')
ba=read('bland_altman')
corr=read('correlation')
step=read('step')
burst=read('burst')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white'})
A='#245a9e'; B='#e07b33'
def plot(name,x,s,m,ylabel,xlabel='',line=False,ref=None):
 fig,ax=plt.subplots(figsize=(7.4,3.5),layout='constrained')
 if line:
  ax.plot(x,s,'o-',color=A,label='SNMP');ax.plot(x,m,'s-',color=B,label='MDT')
  if ref is not None: ax.plot(x,ref,'--',color='#777777',label='Reference')
 else:
  i=np.arange(len(x)); ax.bar(i-.19,s,.38,color=A,label='SNMP');ax.bar(i+.19,m,.38,color=B,label='MDT');ax.set_xticks(i,x)
 ax.set(xlabel=xlabel,ylabel=ylabel);ax.grid(axis='y',alpha=.25);ax.set_axisbelow(True);ax.legend(frameon=False)
 if not line: ax.set_ylim(bottom=0)
 fig.savefig(root/'figures'/f'{name}.png',dpi=300);fig.savefig(root/'figures'/f'{name}.pdf');plt.close(fig)
def vals(data,key,protocol,**filters):
 return [float(r[key]) for r in data if r['protocol']==protocol and all(r[k]==v for k,v in filters.items())]
plot('exp01_bandwidth',['Baseline'],[42.6279467],[251.1114792],'Bandwidth (kbps)')
plot('exp03_completeness',['Completeness'],[99.9723604],[99.3827160],'Nominal completeness (%)')
plot('exp03_timing',['Sampling SD'],[0],[26.8157984],'SD (ms)')
t=[r for r in through if r['interface']=='Gi2']
plot('exp04_throughput',[int(r['rate_mbps']) for r in t],[float(r['snmp_mean_mbps']) for r in t],[float(r['mdt_mean_mbps']) for r in t],'Throughput (Mbps)','Target UDP payload (Mbps)',True,[float(r['reference_payload_mean_mbps']) for r in t])
plot('exp06_update',['Counter update'],[5.002801],[5.005366],'Seconds')
plot('exp06_repeat',['Repeated samples'],[80.0331124],[79.9667221],'Percent (%)')
plot('exp07_delay',['Gi2 RX','Gi4 TX'],[vals(step,'mean_delay_s','SNMP',interface=i,transition_type='all')[0] for i in ['Gi2','Gi4']],[vals(step,'mean_delay_s','MDT',interface=i,transition_type='all')[0] for i in ['Gi2','Gi4']],'Detection delay (s)')
plot('exp08_peak',[1,2,3,5,10],vals(burst,'mean_peak_mbps','SNMP',interface='Gi2'),vals(burst,'mean_peak_mbps','MDT',interface='Gi2'),'Measured peak (Mbps)','Burst duration (s)',True,[5]*5)
plot('exp09_overhead',[0,1,3,5,6],[42.511277,42.345595,42.320383,42.362756,42.349109],[250.232528,248.833963,248.293262,248.538538,248.091430],'Monitoring bandwidth (kbps)','UDP load (Mbps)',True)
plot('exp10_cpu',['Telegraf'],[1.960833],[1.552222],'CPU (%)')
plot('exp10_ram',['Telegraf'],[43.833333],[57.333056],'Memory (MiB)')
plot('exp11_recovery',[5,15,30],[1.129710,1.324278,1.007217],[2.152710,2.766278,2.309883],'Recovery delay (s)','Outage (s)',True)
plot('exp11_gap',[5,15,30],[7,17,31.666667],[8.283667,18.487667,32.977],'Sample gap (s)','Outage (s)',True)
