import csv, tempfile, importlib.util, sys
from pathlib import Path
from unittest.mock import patch
from benchmark import load
for v in ('v1','v2'):
    sort=load(v)
    with tempfile.TemporaryDirectory() as d:
        src,out=Path(d)/'in.csv',Path(d)/'out.csv'
        for label,content,kw in [('duplicado','id,id\n1,2\n',{}),('NaN','id,name\nNaN,a\n',{'key_type':'decimal'}),('CSV malformado','id,name\n1,"unclosed',{})]:
            src.write_text(content)
            try: sort(src,'id',output=out,**kw); print(v,label,'ACEITO')
            except (ValueError,ArithmeticError,csv.Error) as e: print(v,label,'REJEITADO',type(e).__name__)
        src.write_text('id,name\n1,a\n'); out.write_text('anterior')
        original=csv.writer
        class Broken:
            def __init__(self,w): self.w=w
            def writerow(self,row): return self.w.writerow(row)
            def writerows(self,rows): raise OSError('falha de escrita simulada')
        def writer(f,*a,**kw):
            w=original(f,*a,**kw)
            return Broken(w) if Path(f.name)==out or Path(f.name).name.startswith('.sort_') else w
        with patch('csv.writer',writer):
            try: sort(src,'id',output=out)
            except OSError: pass
        print(v,'saída anterior preservada:',out.read_text()=='anterior')
