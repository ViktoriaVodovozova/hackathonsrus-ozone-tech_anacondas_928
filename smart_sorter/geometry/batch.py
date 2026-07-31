from __future__ import annotations
from pathlib import Path
import json
import pandas as pd
from .classifier import GeometryClassifier
from .io import discover_geometry

def classify_directory(input_dir: str|Path, output_dir: str|Path, classifier: GeometryClassifier):
    output=Path(output_dir); output.mkdir(parents=True,exist_ok=True)
    results=[]; sections=[]
    for p in discover_geometry(input_dir):
        r=classifier.classify(p); results.append(r.to_dict())
        for s in r.sections:
            sections.append({"object_name":r.object_name,**s.to_dict()})
    df=pd.DataFrame(results)
    if not df.empty:
        dims=pd.DataFrame(df.pop('dimensions_mm').tolist(),columns=['dim_1_mm','dim_2_mm','dim_3_mm'])
        df=pd.concat([df,dims],axis=1)
    sdf=pd.DataFrame(sections)
    df.to_csv(output/'geometry_results_stage2.csv',index=False,encoding='utf-8-sig')
    sdf.to_csv(output/'sections_stage2.csv',index=False,encoding='utf-8-sig')
    (output/'geometry_results_stage2.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    return df,sdf
