from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

def save_stage3_reports(results: pd.DataFrame, output_dir: str|Path):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    results.to_csv(output_dir/'stage3_simulation_results.csv',index=False,encoding='utf-8-sig')
    summary=results.groupby(['target_zone','status']).size().reset_index(name='count')
    summary.to_csv(output_dir/'stage3_zone_summary.csv',index=False,encoding='utf-8-sig')

    fig,ax=plt.subplots(figsize=(7,4))
    results['target_zone'].value_counts().plot(kind='bar',ax=ax)
    ax.set_title('Распределение объектов по зонам')
    ax.set_xlabel('Зона'); ax.set_ylabel('Количество')
    fig.tight_layout(); fig.savefig(output_dir/'stage3_zone_distribution.png',dpi=160); plt.close(fig)

    fig,ax=plt.subplots(figsize=(7,4))
    ax.bar(results['object_name'],results['cycle_time_s'])
    ax.set_title('Расчётное время цикла')
    ax.set_ylabel('Время, с'); ax.tick_params(axis='x',rotation=55)
    fig.tight_layout(); fig.savefig(output_dir/'stage3_cycle_time.png',dpi=160); plt.close(fig)
    return summary
