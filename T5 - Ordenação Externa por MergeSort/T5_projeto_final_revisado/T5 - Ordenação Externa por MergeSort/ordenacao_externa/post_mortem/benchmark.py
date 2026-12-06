"""Benchmark reproduzível em processos separados; RSS via resource (Linux)."""
import csv, hashlib, importlib.util, json, resource, statistics, subprocess, sys, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def load(version):
    path=ROOT/('post_mortem/v1/external_merge_sort.py' if version=='v1' else 'external_merge_sort.py')
    spec=importlib.util.spec_from_file_location('sort_impl',path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.external_merge_sort

def worker(version,order):
    sort=load(version)
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/'out.csv'; t=time.perf_counter(); stats=sort(ROOT/'data/dataset.csv','DRE',order,output=out); elapsed=time.perf_counter()-t
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # Validação fora da medição de tempo e RSS: igualdade de todos os registros.
        with (ROOT/'data/dataset.csv').open(encoding='utf-8',newline='') as f:
            r=csv.reader(f); header=next(r); expected=sorted(r,key=lambda x:int(x[0]),reverse=order=='desc')
        with out.open(encoding='utf-8',newline='') as f:
            r=csv.reader(f); assert next(r)==header; assert list(r)==expected
        return dict(version=version,order=order,seconds=elapsed,rss_kib=rss,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),**stats)
if __name__=='__main__':
    if len(sys.argv)>1: print(json.dumps(worker(*sys.argv[1:])))
    else:
        results=[]
        for order in ('asc','desc'):
            for _ in range(1):
                for v in ('v1','v2'):
                    results.append(json.loads(subprocess.check_output([sys.executable,__file__,v,order],text=True)))
        print(json.dumps(results,indent=2))
