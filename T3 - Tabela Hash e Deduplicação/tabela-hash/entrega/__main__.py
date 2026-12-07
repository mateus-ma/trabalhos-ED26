"""Roteiro da entrega da T3.

  python -m entrega                     situação de cada passo e o próximo a fazer
  python -m entrega continuar           executa, em ordem, os passos automáticos pendentes ou
                                        desatualizados; para no primeiro erro ou passo manual
  python -m entrega rodar <passo>       executa um passo automático (mesmo que já esteja ok)
  python -m entrega marcar <passo> [nota]   confirma um passo manual (revisao, publicacao, ava)
  python -m entrega desmarcar <passo>   volta um passo para pendente
  python -m entrega lista               descreve todos os passos
"""
import sys

from . import passos as P

SIMBOLO = {"ok": "[ok]", "pendente": "[  ]", "desatualizado": "[~~]", "falhou": "[!!]"}


def _status(estado) -> int:
    print(f"Entrega da Tarefa 07 (T3) - Tabela de Hashing    prazo: {P.PRAZO}\n")
    proximo = None
    for i, passo in enumerate(P.PASSOS, 1):
        sit = P.situacao(passo, estado)
        tipo = "manual" if passo.manual else "auto"
        print(f" {SIMBOLO[sit]} {i:2d}. {passo.nome:<13} {tipo:<6} {passo.titulo}")
        reg = estado.get(passo.nome)
        if reg:
            primeira = (reg.get("mensagem") or "").splitlines()[0][:110] if reg.get("mensagem") else ""
            print(f"{'':10}{sit} em {reg.get('quando')}: {primeira}")
        if proximo is None and sit != "ok":
            proximo = passo
    print("\nLegenda: [ok] concluído  [  ] pendente  [~~] desatualizado (algo mudou depois)  [!!] falhou")
    if proximo is None:
        print("\nTudo concluído.")
        return 0
    print(f"\nPróximo passo: {proximo.nome} - {proximo.titulo}")
    if proximo.manual:
        print(_recuo(proximo.instrucoes))
    else:
        print("  python -m entrega continuar")
        reg = estado.get(proximo.nome)
        if reg and reg.get("status") == "falhou":
            print(_recuo(reg.get("mensagem", "")))
        elif proximo.instrucoes:
            print(_recuo(proximo.instrucoes))
    return 0


def _recuo(texto: str) -> str:
    return "\n".join("  " + l for l in texto.splitlines())


def _continuar(estado) -> int:
    for passo in P.PASSOS:
        sit = P.situacao(passo, estado)
        if sit == "ok" and not passo.sempre:
            continue
        if passo.manual:
            if sit == "ok":
                continue
            print(f"\n>> {passo.nome}: passo manual - {passo.titulo}")
            print(_recuo(passo.instrucoes))
            return 0
        print(f"\n>> {passo.nome}: {passo.titulo} ...", flush=True)
        ok = P.executa(passo, estado)
        print(_recuo(estado[passo.nome]["mensagem"]))
        if not ok:
            print(f"\nParou em '{passo.nome}'. Corrija e rode 'python -m entrega continuar' de novo.")
            return 1
    print("\nTodos os passos concluídos.")
    return 0


def _passo(nome):
    if nome not in P.POR_NOME:
        print(f"passo desconhecido: {nome}; passos: {', '.join(P.POR_NOME)}")
        return None
    return P.POR_NOME[nome]


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    cmd = args.pop(0) if args else "status"
    estado = P.carrega_estado()
    if cmd == "status":
        return _status(estado)
    if cmd == "continuar":
        return _continuar(estado)
    if cmd == "lista":
        for i, passo in enumerate(P.PASSOS, 1):
            print(f"{i:2d}. {passo.nome} ({'manual' if passo.manual else 'auto'}): {passo.titulo}")
            if passo.instrucoes:
                print(_recuo(passo.instrucoes))
        return 0
    if cmd in ("rodar", "marcar", "desmarcar"):
        if not args:
            print(f"uso: python -m entrega {cmd} <passo>")
            return 2
        passo = _passo(args[0])
        if passo is None:
            return 2
        if cmd == "rodar":
            if passo.manual:
                print(f"'{passo.nome}' é manual:\n{_recuo(passo.instrucoes)}")
                return 2
            ok = P.executa(passo, estado)
            print(_recuo(estado[passo.nome]["mensagem"]))
            return 0 if ok else 1
        if cmd == "marcar":
            if not passo.manual:
                print(f"'{passo.nome}' é automático: use 'python -m entrega rodar {passo.nome}'")
                return 2
            P.marca(passo, estado, " ".join(args[1:]))
        else:
            P.desmarca(passo, estado)
        print(f"{passo.nome}: {P.situacao(passo, estado)}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
