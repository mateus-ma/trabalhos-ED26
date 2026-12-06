import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from external_merge_sort import external_merge_sort

class SortTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.src, self.out = self.root/'in.csv', self.root/'out.csv'
    def write(self, rows, header=('id','name')):
        with self.src.open('w', encoding='utf-8', newline='') as f:
            csv.writer(f).writerows([header,*rows])
    def read(self):
        with self.out.open(encoding='utf-8', newline='') as f:
            return list(csv.reader(f))
    def sort(self, col='id', order='asc', **kw):
        return external_merge_sort(self.src,col,order,output=self.out,**kw)
    def test_orders_stability_odd_runs(self):
        rows = [['10','a'],['2','b'],['2','c'],['1','d'],['9','e']]
        self.write(rows)
        for order,col in [('asc','id'),('desc',0)]:
            s=self.sort(col,order,buffer_bytes=400)
            self.assertEqual(self.read(), [['id','name']]+sorted(rows,key=lambda r:int(r[0]),reverse=order=='desc'))
            self.assertEqual((s['runs'],s['merges']),(5,4))
            self.assertLessEqual(s['peak_estimated_buffer'],400)
    def test_header_only(self):
        self.write([]); self.assertEqual(self.sort()['runs'],0); self.assertEqual(self.read(),[['id','name']])
    def test_single(self):
        self.write([['1','a']]); self.assertEqual(self.sort()['merges'],0)
    def test_empty(self):
        self.src.touch()
        with self.assertRaises(ValueError): self.sort()
    def test_invalid_column(self):
        self.write([['1','a']])
        for c in ('missing',-1,2,True):
            with self.assertRaises(ValueError): self.sort(c)
    def test_invalid_rows(self):
        for rows in ([['1']], [['','a']], [['x','a']]):
            self.write(rows)
            with self.assertRaises(ValueError): self.sort()
    def test_duplicate_header(self):
        self.write([['1','2']], ('id','id'))
        with self.assertRaises(ValueError): self.sort()
    def test_decimal_nonfinite(self):
        for value in ('NaN','Infinity','-Infinity'):
            self.write([[value,'a']])
            with self.assertRaises(ValueError): self.sort(key_type='decimal')
    def test_decimal(self):
        self.write([['10.1','a'],['2.01','b'],['-1','c']]); self.sort(key_type='decimal',buffer_bytes=500)
        self.assertEqual([r[0] for r in self.read()[1:]],['-1','2.01','10.1'])
    def test_text_and_csv(self):
        rows=[['z','a,b'],['a','linha\nseguinte'],['é','"aspas"']]; self.write(rows); self.sort(key_type='text',buffer_bytes=500)
        self.assertEqual(self.read()[1:],sorted(rows))
    def test_oversize(self):
        self.write([['1','a'*1000]])
        with self.assertRaises(ValueError): self.sort(buffer_bytes=400)
    def test_atomic_failure(self):
        self.write([['1','a']]); self.out.write_text('anterior')
        with patch('external_merge_sort.os.replace',side_effect=OSError('falha simulada')):
            with self.assertRaises(OSError): self.sort()
        self.assertEqual(self.out.read_text(),'anterior'); self.assertEqual(set(self.root.iterdir()),{self.src,self.out})
    def test_cleanup(self):
        self.write([['2','a'],['1','b']]); work=self.root/'tmp'; work.mkdir()
        with patch('tempfile.tempdir',str(work)):
            self.sort(buffer_bytes=400); self.assertEqual(list(work.iterdir()),[])
            self.write([['1','a'],['x','b']]);
            with self.assertRaises(ValueError): self.sort(buffer_bytes=400)
            self.assertEqual(list(work.iterdir()),[])
    def test_same_file(self):
        self.write([['1','a']]);
        with self.assertRaises(ValueError): external_merge_sort(self.src,'id',output=self.src)
    def test_malformed_csv(self):
        self.src.write_text('id,name\n1,"unclosed')
        with self.assertRaises(csv.Error): self.sort()

if __name__=='__main__': unittest.main()
