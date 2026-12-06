import csv
import tempfile
import unittest
from pathlib import Path
from external_merge_sort import external_merge_sort

class InitialTests(unittest.TestCase):
    def test_both_orders(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d)/'in.csv', Path(d)/'out.csv'
            rows = [['10','a'],['2','b'],['2','c'],['1','d'],['9','e']]
            with src.open('w', newline='') as f:
                csv.writer(f).writerows([['id','name'], *rows])
            for order, column in [('asc','id'),('desc',0)]:
                stats = external_merge_sort(src,column,order,output=out,buffer_bytes=400)
                with out.open(newline='') as f:
                    actual = list(csv.reader(f))[1:]
                self.assertEqual(actual, sorted(rows,key=lambda r:int(r[0]),reverse=order=='desc'))
                self.assertGreater(stats['runs'],1)

if __name__ == '__main__':
    unittest.main()
