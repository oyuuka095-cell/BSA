"""Recreate plots from the transcribed EXP-00 measurements (not simulated data)."""
from pathlib import Path
import csv, statistics as st
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
BASE=Path(__file__).resolve().parents[1]
D=BASE/'data'; F=BASE/'figures'; D.mkdir(exist_ok=True); F.mkdir(exist_ok=True)
rates=[3,4,5,6,7,8,10]
mean=[[2.9992,2.9992,0,.8785],[3.9979,3.9979,0,.4165],[4.9977,4.9977,0,.2383],[5.9972,5.9512,.7683,.5298],[6.9975,6.5478,6.4259,.4445],[7.9962,7.0689,11.5965,.3531],[9.9967,8.2390,17.5825,.4339]]
sd=[[.0008,.0008,0,.2976],[.0002,.0002,0,.3114],[.0005,.0005,0,.1151],[0,.0014,.0233,.3522],[.0009,.0119,.1619,.2699],[.0004,.0190,.2383,.1530],[.0027,.0437,.4594,.5343]]
runs=[[(2.998,2.998,0,.8047),(3,3,0,1.2061),(2.999,2.999,0,.6247)],[(3.998,3.998,0,.1676),(3.998,3.998,0,.3161),(3.998,3.998,0,.7656)],[(4.998,4.998,0,.3701),(4.997,4.997,0,.1875),(4.997,4.997,0,.1574)],[(5.997,5.952,.7576,.9364),(5.997,5.952,.7523,.3167),(5.997,5.950,.7950,.3363)],[(6.997,6.534,6.6118,.1607),(6.998,6.554,6.3506,.6979),(6.997,6.555,6.3155,.4749)],[(7.996,7.050,11.8329,.1841),(7.996,7.088,11.3565,.4820),(7.997,7.069,11.6002,.3933)],[(9.995,8.256,17.3974,1.0508),(9.995,8.271,17.2445,.1265),(10,8.189,18.1056,.1244)]]
cpu=[[2.21,2.26,2.07,2.96,2.50,3.43,1.83,5.11,2.28,1.90,4.16,5.68],[7.55,8.75,14.10,17.29,58.03,25.96,8.95,12.64,21.58,28.49,13.95,27.37],[212.81,410.06,182.03,188.57,197.98,321.90,350.24,289.92,184.33,188.60,167.77,181.36]]
ram=[[357.8,357.6,358.8,358.5,358.7,358.5,359.5,361.6,361.9,362.2,362,362.8],[325.6,313.7,316.9,317.4,322.2,326.1,324.6,322.8,322.6,323.2,325.8,326.2],[441.8,457.7,445,444.5,448.5,459.3,451.2,454.5,448.5,448.3,442.9,445]]
times=[0,7.420978239,14.652039266,21.839633123,29.224023992,36.418056187,43.678285493,50.903603780,57.091872005,64.415752783,71.637603997,78.917783275]
names=['Telegraf','Grafana','InfluxDB']
def write(name, header, rows):
 with (D/name).open('w',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
write('udp_refined_summary.csv',['offered_mbps','runs','tx_mean','estimated_rx_mean','loss_mean_percent','jitter_mean_ms','tx_sd','estimated_rx_sd','loss_sd','jitter_sd'],[[r,3,*m,*s] for r,m,s in zip(rates,mean,sd)])
write('udp_refined_runs_transcribed.csv',['offered_mbps','run','tx_mbps_rounded','estimated_rx_mbps_rounded','loss_percent','jitter_ms'],[[r,i,*a] for r,rs in zip(rates,runs) for i,a in enumerate(rs,1)])
write('docker_resources.csv',['sample','elapsed_s','container','cpu_percent','memory_mib'],[[i+1,t,n,cpu[k][i],ram[k][i]] for i,t in enumerate(times) for k,n in enumerate(names)])
write('tcp_runs.csv',['run','tx_mbps','rx_mbps','transfer_mib','retransmissions'],[[1,40,39.8,143,2871],[2,35,34.9,125,1863],[3,33.4,33.2,119,1931]])
pilot_r=[1,2,3,4,5,6,8,10,20,30,40];pilot_rx=[.998,2,2.99,3.99,4.99,5.94,7.43,9.63,16.9,23.6,27.6];lost=[0,0,0,0,0,141,1746,1094,9479,19848,38654];total=[3125,6250,9375,12499,15624,18749,24995,31237,62499,93748,124985];jit=[1.023,1.112,.401,.891,.681,1.371,.331,.190,.103,.062,.041]
write('udp_pilot.csv',['offered_mbps','rx_mbps','lost_packets','packets','loss_percent','jitter_ms'],[[r,x,l,t,100*l/t,j] for r,x,l,t,j in zip(pilot_r,pilot_rx,lost,total,jit)])
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.22,'figure.facecolor':'white','axes.facecolor':'white'})
def save(fig,name):
 fig.tight_layout();fig.savefig(F/name,dpi=220,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(7.2,3.4));ax.errorbar(rates,[m[2] for m in mean],yerr=[s[2] for s in sd],marker='o',color='#b45309',capsize=4,lw=2);ax.axvspan(3,5,color='#219653',alpha=.09);ax.set(xlabel='Offered load (Mbps)',ylabel='Packet loss (%)',xticks=rates,ylim=(-.7,20));save(fig,'udp_loss.png')
fig,ax=plt.subplots(figsize=(7.2,3.5));ax.plot(rates,[m[0] for m in mean],marker='o',label='Reported TX',color='#2563eb');ax.errorbar(rates,[m[1] for m in mean],yerr=[s[1] for s in sd],marker='s',label='Estimated RX',color='#138a72',capsize=3);ax.set(xlabel='Offered load (Mbps)',ylabel='Throughput (Mbps)',xticks=rates);ax.legend();save(fig,'udp_throughput.png')
fig,ax=plt.subplots(figsize=(7.2,3.4));ax.errorbar(rates,[m[3] for m in mean],yerr=[s[3] for s in sd],marker='o',color='#6744a8',capsize=4);ax.set(xlabel='Offered load (Mbps)',ylabel='Jitter (ms)',xticks=rates,ylim=(0,None));save(fig,'udp_jitter.png')
fig,axs=plt.subplots(2,1,figsize=(7.6,5.4),sharex=True);colors=['#138a72','#2563eb','#b45309']
for k,n in enumerate(names):
 axs[0].plot(times,cpu[k],marker='o',ms=3,label=n,color=colors[k]);axs[1].plot(times,ram[k],marker='o',ms=3,color=colors[k])
axs[0].set_ylabel('CPU (%)');axs[0].legend(ncol=3,loc='upper right');axs[1].set(xlabel='Elapsed time (s)',ylabel='Memory (MiB)');save(fig,'docker_resources.png')
fig,ax=plt.subplots(figsize=(7.5,3.5));ax.set_xlim(0,10);ax.set_ylim(0,5);ax.axis('off')
nodes={'Client 1':(1.05,3.8),'Client 2':(1.05,1.5),'Switch':(3.4,2.65),'R1 • CSR1000v':(6,2.65),'Client 3':(8.75,2.65),'Collector':(6,.65)}
def link(a,b,l,x,y):
 ax.plot([nodes[a][0],nodes[b][0]],[nodes[a][1],nodes[b][1]],color='#55748d',lw=1.6,zorder=1);ax.text(x,y,l,fontsize=9,ha='center',color='#34435a',bbox=dict(fc='white',ec='none',pad=1))
link('Client 1','Switch','e0 / e0/1',2.14,3.59);link('Client 2','Switch','e0 / e0/2',2.14,1.72);link('Switch','R1 • CSR1000v','e0/3 – Gi2',4.7,2.89);link('R1 • CSR1000v','Client 3','Gi4 – e0',7.36,2.89);link('R1 • CSR1000v','Collector','Gi3 – e1',6.65,1.68)
for n,(x,y) in nodes.items():
 w=1.95 if n.startswith('R1') else 1.7;h=.73
 ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.06',ec='#2e659b',fc='#e9f2fb',zorder=2));ax.text(x,y,n,ha='center',va='center',weight='bold',fontsize=10,zorder=3)
save(fig,'topology.png')
for k,n in enumerate(names):print(n,st.mean(cpu[k]),min(cpu[k]),max(cpu[k]),st.mean(ram[k]),min(ram[k]),max(ram[k]))
print('count',sum([27553,4956,216,156,132,90,84,78,30,18]))
