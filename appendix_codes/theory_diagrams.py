"""Conceptual illustrations, not experimental observations."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
OUT=Path('media'); OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
navy='#18354b'; blue='#16729b'; green='#19806c'; grey='#637485'
def canvas(w=10,h=3):
    fig,ax=plt.subplots(figsize=(w,h)); ax.set_xlim(0,10); ax.set_ylim(0,h); ax.axis('off')
    fig.patch.set_facecolor('white'); return fig,ax
def box(ax,x,y,w,h,title,sub='',color=blue):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.04,rounding_size=.09',facecolor='#f2f7fa',edgecolor=color,linewidth=1.5))
    ax.text(x+w/2,y+h*(.64 if sub else .5),title,ha='center',va='center',weight='bold',color=navy,fontsize=11)
    if sub: ax.text(x+w/2,y+h*.27,sub,ha='center',va='center',color=grey,fontsize=9)
def arrow(ax,x1,y1,x2,y2,label='',color=blue):
    ax.annotate('',(x2,y2),(x1,y1),arrowprops={'arrowstyle':'-|>','lw':1.7,'color':color})
    if label: ax.text((x1+x2)/2,(y1+y2)/2+.12,label,ha='center',va='bottom',fontsize=9,color=color)
def save(fig,name):
    fig.savefig(OUT/name,dpi=220,bbox_inches='tight',pad_inches=.13,facecolor='white'); plt.close(fig)
fig,ax=plt.subplots(figsize=(9,3.15))
x=np.arange(16); y=100+20*(x//5)
ax.step(x,y,where='post',color=blue,lw=2,label='Тоолуурын шинэчлэлт (5 с)')
ax.scatter(x,y,c=[green if i%5==0 else grey for i in x],s=36,zorder=3,label='Секунд тутмын дээж')
ax.set(xlabel='Хугацаа (с)',ylabel='Тоолуурын утга (жишээ)',xticks=x,ylim=(94,169))
ax.spines[['top','right']].set_visible(False); ax.grid(alpha=.18); ax.legend(loc='upper left',frameon=False)
fig.tight_layout(); save(fig,'sampling_interval.png')
fig,ax=canvas(10,4.2)
for y,title in [(2.65,'SNMP — хүсэлтээр'),(.55,'MDT — захиалгаар')]:
    ax.text(5,y+1.16,title,weight='bold',ha='center',color=navy,fontsize=13)
    box(ax,.25,y,2.4,.8,'Төхөөрөмж','Өгөгдлийн эх үүсвэр')
    box(ax,7.35,y,2.4,.8,'Цуглуулагч','Хүлээн авах')
arrow(ax,7.35,3.22,2.65,3.22,'GetBulk хүсэлт')
arrow(ax,2.65,2.82,7.35,2.82,'Response хариу',green)
arrow(ax,2.65,1.12,7.35,1.12,'Өгөгдөл 1',green)
arrow(ax,2.65,.72,7.35,.72,'Өгөгдөл 2, 3, …',green)
save(fig,'snmp_mdt_comparison.png')
fig,ax=canvas(10,2.3)
for i,(title,sub) in enumerate([('IOS-XE','Тоолуур'),('Telegraf','Цуглуулах'),('InfluxDB','Хадгалах'),('Grafana','Дүрслэх')]):
    box(ax,.12+i*2.5,.75,2.1,.95,title,sub)
    if i<3: arrow(ax,2.22+i*2.5,1.23,2.62+i*2.5,1.23)
ax.text(5,.28,'Хугацааны тэмдэглэгээ → хугацааны цуваа → асуулга ба график',ha='center',color=grey)
save(fig,'telemetry_pipeline.png')
fig,ax=plt.subplots(figsize=(9,3.15))
t=np.linspace(0,10,1001); actual=np.where((t>=2)&(t<3),5,0)
ax.plot(t,actual,color=blue,lw=2,label='1 с үргэлжилсэн ачаалал')
ax.step([0,5,10],[1,0,0],where='post',color=green,lw=2,linestyle='--',label='5 с цонхны дундаж')
ax.axvspan(0,5,color=blue,alpha=.06); ax.set(xlabel='Хугацаа (с)',ylabel='Хурд (Мбит/с)',ylim=(-.15,5.8),xticks=range(11))
ax.grid(alpha=.18); ax.spines[['top','right']].set_visible(False); ax.legend(frameon=False,loc='upper right')
fig.tight_layout(); save(fig,'theory_burst.png')
