from __future__ import annotations
import argparse, json
from pathlib import Path
from .classifier import GeometryClassifier
from .config import GeometryConfig
from .batch import classify_directory

def main():
    p=argparse.ArgumentParser(description='SmartSorter geometry classifier')
    p.add_argument('input',help='STL/STEP file or directory')
    p.add_argument('--config',default='configs/geometry.yaml')
    p.add_argument('--output',default='data/processed')
    p.add_argument('--include-sections',action='store_true')
    a=p.parse_args(); cfg=GeometryConfig.from_yaml(a.config); clf=GeometryClassifier(cfg); inp=Path(a.input)
    if inp.is_dir():
        df,_=classify_directory(inp,a.output,clf); print(df.to_string(index=False))
    else:
        print(json.dumps(clf.classify(inp).to_dict(a.include_sections),ensure_ascii=False,indent=2))
if __name__=='__main__': main()
