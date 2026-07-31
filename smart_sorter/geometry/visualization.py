from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

def plot_summary(results: pd.DataFrame, output: str|Path):
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(11,6))
    ordered=results.sort_values('circle_score')
    ax.barh(ordered['object_name'],ordered['circle_score'])
    ax.set_xlabel('Итоговый score круглого сечения'); ax.set_title('Geometry Engine: анализ формы')
    fig.tight_layout(); fig.savefig(output/'circle_score_stage2.png',dpi=180,bbox_inches='tight'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4)); counts=results['target_zone'].value_counts().reindex(['B','C','D'],fill_value=0)
    ax.bar(counts.index,counts.values); ax.set_xlabel('Зона'); ax.set_ylabel('Количество'); ax.set_title('Распределение по зонам')
    for i,v in enumerate(counts): ax.text(i,v+0.05,str(v),ha='center')
    fig.tight_layout(); fig.savefig(output/'zones_stage2.png',dpi=180,bbox_inches='tight'); plt.close(fig)
