from pathlib import Path
import csv
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
with (ROOT/'data/bland_altman.csv').open() as f:
    rows=[r for r in csv.DictReader(f) if r['experiment']=='EXP-04' and r['group'].endswith('all_rates')]
fig,ax=plt.subplots(figsize=(8,3.3))
for i,r in enumerate(rows):
    b,l,h=map(float,(r['bias'],r['loa_lower'],r['loa_upper']))
    ax.errorbar(b,i,xerr=[[b-l],[h-b]],fmt='o',capsize=5,color=['#245b91','#c46a28'][i])
ax.axvline(0,color='gray',ls='--')
ax.set_yticks(range(len(rows)),[r['group'].split('_')[0] for r in rows])
ax.set_xlabel('MDT − SNMP (Мбит/с)')
ax.set_title('Дундаж зөрүү ба тохирлын хязгаар')
ax.grid(axis='x',alpha=.2)
fig.tight_layout()
fig.savefig(ROOT/'figures/agreement_limits.pdf')
plt.close(fig)
fig,axes=plt.subplots(1,3,figsize=(10,3.4))
for ax,(title,vals) in zip(axes,[('Нэмэлт урсгал (кбит/с)',[42.38,248.80]),('Тоолуурын шинэчлэлт (с)',[5.0028,5.0054]),('Сэргэлт (с)',[1.154,2.410])]):
    bars=ax.bar(['SNMP','MDT'],vals,color=['#245b91','#c46a28'],width=.55)
    ax.bar_label(bars,fmt='%.3g',padding=3)
    ax.set_ylim(0,max(vals)*1.25); ax.set_title(title,fontsize=10); ax.grid(axis='y',alpha=.2)
fig.tight_layout()
fig.savefig(ROOT/'figures/summary_comparison.pdf')
