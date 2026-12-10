"""MergeSort externo estável: runs limitados por orçamento estimado e merge recursivo."""
import csv
import os
import sys
import tempfile
from pathlib import Path
from decimal import Decimal

# Ordenação externa por MergeSort
# Coordena a formação dos runs, a intercalação em disco e a escrita do CSV final.
def external_merge_sort(source, column, order='asc', *, output=None,
                        buffer_bytes=1048576, key_type='int'):
    # Validação dos parâmetros
    # Resolve os caminhos, exige arquivos distintos e configura a ordem e o tipo de chave.
    source = Path(source)
    output = Path(output) if output else source.with_name(source.stem + '_ordenado.csv')
    if source.resolve() == output.resolve() or (output.exists() and source.samefile(output)):
        raise ValueError('Entrada e saída devem ser diferentes')
    if order not in ('asc', 'desc') or type(buffer_bytes) is not int or buffer_bytes <= 0:
        raise ValueError('Ordem ou buffer inválido')
    if key_type not in ('int', 'decimal', 'text'):
        raise ValueError('Tipo de chave inválido')
    convert = {'int': int, 'decimal': Decimal, 'text': str}[key_type]
    reverse = order == 'desc'
    stats = dict(records=0, runs=0, merges=0, peak_estimated_buffer=0, key_conversions=0)
    with tempfile.TemporaryDirectory(prefix='external_sort_') as tmp:
        root = Path(tmp)

        # Identificação dos runs temporários
        # Calcula o caminho de cada run inicial pelo seu índice.
        def run_path(i):
            return root / f'run_{i}.csv'
        # Leitura do cabeçalho e seleção da chave
        # Valida o cabeçalho e localiza a coluna pelo nome ou índice.
        with source.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f, strict=True)
            header = next(reader, None)
            if not header or any(not h.strip() for h in header) or len(set(header)) != len(header):
                raise ValueError('Cabeçalho ausente, vazio ou duplicado')
            if type(column) is int:
                idx = column
            elif isinstance(column, str):
                idx = header.index(column)
            else:
                raise ValueError('Coluna inválida')
            if not 0 <= idx < len(header):
                raise ValueError('Índice inválido')

            # Validação e conversão da chave
            # Confere o registro e obtém o valor comparável da coluna selecionada.
            def key(row):
                if len(row) != len(header) or not row[idx].strip():
                    raise ValueError('Registro inválido ou chave vazia')
                k = convert(row[idx])
                if isinstance(k, Decimal) and not k.is_finite():
                    raise ValueError('Chave decimal não finita')
                stats['key_conversions'] += 1
                return k
            buffer, used = [], 0

            # Ordenação e gravação de um run
            # Ordena o buffer em memória, grava um CSV temporário e esvazia o buffer.
            def flush():
                if not buffer:
                    return
                buffer.sort(key=lambda item: item[0], reverse=reverse)
                with run_path(stats['runs']).open('w', encoding='utf-8', newline='') as out:
                    csv.writer(out).writerows(row for _, row in buffer)
                stats['runs'] += 1
                buffer.clear()
            # Formação dos runs
            # Lê uma linha por vez e descarrega o buffer antes de exceder o orçamento estimado.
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

        # Intercalação sequencial de dois runs
        # Compara os registros correntes, grava o escolhido e avança no arquivo de origem.
        def merge(left, right, dest):
            with left.open(encoding='utf-8', newline='') as lf, right.open(encoding='utf-8', newline='') as rf, dest.open('w', encoding='utf-8', newline='') as df:
                a, b = csv.reader(lf), csv.reader(rf)
                w = csv.writer(df)
                x, y = next(a, None), next(b, None)
                kx = key(x) if x is not None else None
                ky = key(y) if y is not None else None
                while x is not None and y is not None:
                    # Escolha do próximo registro e estabilidade
                    # Em caso de empate, o run esquerdo fornece o registro que apareceu antes na entrada.
                    if (kx >= ky if reverse else kx <= ky):
                        w.writerow(x)
                        x = next(a, None)
                        kx = key(x) if x is not None else None
                    else:
                        w.writerow(y)
                        y = next(b, None)
                        ky = key(y) if y is not None else None
                if x is not None:
                    w.writerow(x)
                    w.writerows(a)
                if y is not None:
                    w.writerow(y)
                    w.writerows(b)
            # Limpeza dos runs consumidos
            # Apaga os dois arquivos de entrada após gravar o resultado da intercalação.
            left.unlink()
            right.unlink()
            stats['merges'] += 1
            return dest

        # Divisão recursiva dos runs
        # Um run é o caso-base. Divide o intervalo ao meio e intercala as duas metades.
        def divide(lo, hi):
            if hi-lo == 1:
                return run_path(lo)
            mid = (lo+hi)//2
            return merge(divide(lo, mid), divide(mid, hi), root / f'merge_{lo}_{hi}.csv')
        # Início da intercalação
        # Chama a divisão sobre todos os runs quando o CSV tem registros.
        final = divide(0, stats['runs']) if stats['runs'] else None
        # Mesmo diretório da saída: substituição atômica no mesmo sistema de arquivos.
        # Escrita do CSV final
        # Grava o cabeçalho e o resultado em um arquivo de estágio antes de substituir a saída.
        staged = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='', dir=output.parent, prefix='.sort_', delete=False) as f:
                staged = Path(f.name)
                writer = csv.writer(f)
                writer.writerow(header)
                if final is not None:
                    with final.open(encoding='utf-8', newline='') as inp:
                        writer.writerows(csv.reader(inp))
            os.replace(staged, output)
        finally:
            if staged is not None:
                staged.unlink(missing_ok=True)
    return stats
