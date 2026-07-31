from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import argparse
from smart_sorter.simulation import find_geometry_csv, load_geometry_results, DigitalTwin, save_stage3_reports

def main():
    p=argparse.ArgumentParser(description='Lightweight digital twin for SmartSorter')
    p.add_argument('--root',default='.')
    p.add_argument('--csv',default=None)
    p.add_argument('--output',default='reports/stage3_figures')
    p.add_argument('--max-animations',type=int,default=3)
    p.add_argument('--fps',type=int,default=12)
    args=p.parse_args()
    root=Path(args.root).resolve()
    csv=Path(args.csv) if args.csv else find_geometry_csv(root)
    _,items=load_geometry_results(csv)
    twin=DigitalTwin(fps=args.fps)
    results=twin.run_batch(items,root/args.output,args.max_animations)
    save_stage3_reports(results,root/args.output)
    print(results.to_string(index=False))
    print(f'Результаты: {root/args.output}')

if __name__=='__main__': main()
