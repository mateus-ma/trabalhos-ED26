"""Ordenação externa estável por MergeSort recursivo (versão inicial)."""
import csv
import sys
import tempfile
from pathlib import Path
from decimal import Decimal
from contextlib import ExitStack


def external_merge_sort(source, column, order='asc', *, output=None,
                        buffer_bytes=1048576, key_type='int'):
    """column: nome ou índice de base zero; buffer: orçamento estimado de runs."""
    source = Path(source)
    output = Path(output) if output else source.with_name(source.stem + '_ordenado.csv')
    if source.resolve() == output.resolve():
        raise ValueError('Entrada e saída devem ser diferentes')
    if order not in ('asc', 'desc') or buffer_bytes <= 0:
        raise ValueError('Ordem ou buffer inválido')
    convert = {'int': int, 'decimal': Decimal, 'text': str}[key_type]
    reverse = order == 'desc'
    stats = {'records': 0, 'runs': 0, 'merges': 0, 'peak_estimated_buffer': 0}
    with tempfile.TemporaryDirectory(prefix='external_sort_') as tmp:
        root = Path(tmp)
        def path():
            f = tempfile.NamedTemporaryFile(dir=root, suffix='.csv', delete=False)
            f.close()
            return Path(f.name)
        with source.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header:
                raise ValueError('CSV sem cabeçalho')
            idx = column if isinstance(column, int) else header.index(column)
            if not 0 <= idx < len(header):
                raise ValueError('Índice inválido')
            def key(row):
                if len(row) != len(header) or not row[idx].strip():
                    raise ValueError('Registro inválido ou chave vazia')
                return convert(row[idx])
            runs, buffer, used = [], [], 0
            def flush():
                if not buffer:
                    return
                buffer.sort(key=lambda item: item[0], reverse=reverse)
                p = path()
                with p.open('w', encoding='utf-8', newline='') as out:
                    csv.writer(out).writerows(row for _, row in buffer)
                runs.append(p)
                buffer.clear()
            for row in reader:
                k = key(row)
                size = sys.getsizeof(row) + sum(map(sys.getsizeof, row)) + sys.getsizeof(k) + 96
                if size > buffer_bytes:
                    raise ValueError('Registro excede o orçamento do buffer')
                if used + size > buffer_bytes:
                    flush()
                    used = 0
                buffer.append((k, row))
                used += size
                stats['records'] += 1
                stats['peak_estimated_buffer'] = max(stats['peak_estimated_buffer'], used)
            flush()
        stats['runs'] = len(runs)
        def merge(left, right):
            dest = path()
            with ExitStack() as stack:
                a, b = [csv.reader(stack.enter_context(p.open(encoding='utf-8', newline=''))) for p in (left, right)]
                w = csv.writer(stack.enter_context(dest.open('w', encoding='utf-8', newline='')))
                x, y = next(a, None), next(b, None)
                while x is not None and y is not None:
                    take_left = key(x) >= key(y) if reverse else key(x) <= key(y)
                    if take_left:
                        w.writerow(x)
                        x = next(a, None)
                    else:
                        w.writerow(y)
                        y = next(b, None)
                if x is not None:
                    w.writerow(x)
                    w.writerows(a)
                if y is not None:
                    w.writerow(y)
                    w.writerows(b)
            left.unlink()
            right.unlink()
            stats['merges'] += 1
            return dest
        def divide(lo, hi):
            if hi-lo == 1:
                return runs[lo]
            mid = (lo+hi)//2
            return merge(divide(lo, mid), divide(mid, hi))
        final = divide(0, len(runs)) if runs else None
        with output.open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            if final:
                with final.open(encoding='utf-8', newline='') as inp:
                    writer.writerows(csv.reader(inp))
    return stats
