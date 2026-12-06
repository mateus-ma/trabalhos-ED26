"""Roteiro da entrega: impressão digital, estado dos passos e extração de prompts."""
import json
import os
import shutil
import tempfile
import unittest

from entrega import passos as P
from entrega import prompts as PR


def _le(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


class _RaizTemporaria(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self._orig = (P.RAIZ, P.ESTADO)
        P.RAIZ, P.ESTADO = self.dir, os.path.join(self.dir, "entrega", "estado.json")

    def tearDown(self):
        P.RAIZ, P.ESTADO = self._orig
        shutil.rmtree(self.dir, ignore_errors=True)

    def escreve(self, rel, conteudo, modo="w"):
        caminho = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, modo + ("b" if isinstance(conteudo, bytes) else ""), **({} if isinstance(conteudo, bytes) else {"encoding": "utf-8", "newline": ""})) as f:
            f.write(conteudo)


class TesteImpressaoEEstado(_RaizTemporaria):
    def test_impressao_muda_com_o_conteudo_e_ignora_crlf(self):
        self.escreve("a/x.py", b"um\ndois\n")
        h1 = P.impressao(["a/*.py"])
        self.escreve("a/x.py", b"um\r\ndois\r\n")
        self.assertEqual(P.impressao(["a/*.py"]), h1)
        self.escreve("a/x.py", b"um\ntres\n")
        self.assertNotEqual(P.impressao(["a/*.py"]), h1)
        self.escreve("a/y.py", b"")
        self.assertNotEqual(P.impressao(["a/*.py"]), P.impressao(["a/x.py"]))

    def test_ciclo_de_um_passo_automatico(self):
        self.escreve("src/m.py", "v1")
        chamadas = []

        def roda():
            chamadas.append(1)
            self.escreve("saida.txt", "ok")
            return True, "feito"

        passo = P.Passo("teste", "um passo", roda, entradas=["src/*.py"], saidas=["saida.txt"])
        estado = P.carrega_estado()
        self.assertEqual(P.situacao(passo, estado), "pendente")
        self.assertTrue(P.executa(passo, estado))
        self.assertEqual(P.situacao(passo, estado), "ok")
        self.assertEqual(P.carrega_estado()["teste"]["mensagem"], "feito")     # persistido em disco
        self.escreve("src/m.py", "v2")                                         # entrada mudou
        self.assertEqual(P.situacao(passo, P.carrega_estado()), "desatualizado")
        P.executa(passo, estado)
        os.remove(os.path.join(self.dir, "saida.txt"))                         # saída sumiu
        self.assertEqual(P.situacao(passo, estado), "desatualizado")
        self.assertEqual(len(chamadas), 2)

    def test_falha_e_excecao_ficam_registradas(self):
        def explode():
            raise RuntimeError("quebrou")
        passo = P.Passo("x", "x", explode)
        estado = {}
        self.assertFalse(P.executa(passo, estado))
        self.assertEqual(P.situacao(passo, estado), "falhou")
        self.assertIn("quebrou", estado["x"]["mensagem"])

    def test_passo_manual(self):
        passo = P.Passo("revisao", "revisão")
        estado = {}
        with self.assertRaises(ValueError):
            P.executa(passo, estado)
        P.marca(passo, estado, "revisado por fulano")
        self.assertEqual(P.situacao(passo, estado), "ok")
        self.assertEqual(P.carrega_estado()["revisao"]["mensagem"], "revisado por fulano")
        P.desmarca(passo, estado)
        self.assertEqual(P.situacao(passo, P.carrega_estado()), "pendente")

    def test_contagem_de_paginas_de_pdf(self):
        self.escreve("d.pdf", b"%PDF /Type /Pages /Kids [] /Type /Page x /Type/Page y /Type /Catalog")
        self.assertEqual(P.paginas_pdf(os.path.join(self.dir, "d.pdf")), 2)


class TesteRoteiroReal(unittest.TestCase):
    def test_passos_bem_formados(self):
        nomes = [p.nome for p in P.PASSOS]
        self.assertEqual(len(nomes), len(set(nomes)))
        self.assertEqual(nomes[0], "ambiente")
        self.assertLess(nomes.index("testes"), nomes.index("relatorio"))
        self.assertLess(nomes.index("relatorio"), nomes.index("verificacao"))
        for p in P.PASSOS:
            if p.manual:
                self.assertIn("python -m entrega marcar", p.instrucoes, p.nome)


def _linha(**d):
    return json.dumps(d, ensure_ascii=False)


REGISTRO = [
    _linha(type="user", timestamp="2026-12-06T20:00:00.000Z", origin={"kind": "human"}, uuid="u0",
           sessionId="s", message={"content": "antes da T3"}),
    _linha(type="user", timestamp="2026-12-06T21:41:37.392Z", origin={"kind": "human"}, uuid="u1",
           sessionId="s", message={"content": [{"type": "text", "text": "Você consegue acessar a T3 ?"},
                                               {"type": "text", "text": "<ide_selection>x</ide_selection>"}]}),
    _linha(type="assistant", timestamp="2026-12-06T21:42:00Z", uuid="a1", sessionId="s",
           message={"content": [{"type": "tool_use", "id": "t1", "name": "AskUserQuestion", "input": {}},
                                {"type": "tool_use", "id": "t2", "name": "Bash", "input": {}}]}),
    _linha(type="user", timestamp="2026-12-06T21:42:10Z", uuid="u2", sessionId="s",
           message={"content": [{"type": "tool_result", "tool_use_id": "t1", "content": "escolheu: A"},
                                {"type": "tool_result", "tool_use_id": "t2", "content": "saida do bash"}]}),
    _linha(type="user", timestamp="2026-12-06T22:00:00Z", isCompactSummary=True, uuid="u3", sessionId="s",
           message={"content": "resumo automático"}),
    _linha(type="user", timestamp="2026-12-06T22:01:00Z", origin={"kind": "human"}, uuid="u4", sessionId="s",
           message={"content": "<system-reminder>lembrete</system-reminder>pode commitar"}),
    "linha que não é json",
]


class TestePrompts(unittest.TestCase):
    def test_le_registro_filtra_e_preserva_o_texto(self):
        ps = PR.le_registro(REGISTRO)
        self.assertEqual([(p.tipo, p.texto) for p in ps],
                         [("mensagem", "Você consegue acessar a T3 ?"), ("resposta", "escolheu: A"),
                          ("mensagem", "pode commitar")])

    def test_pasta_de_projeto(self):
        self.assertEqual(PR.pasta_de_projeto("c:\\Users\\R\\a_b.c"), "c--Users-R-a-b-c")

    def test_registro_incremental_sem_repetir(self):
        base = tempfile.mkdtemp()
        try:
            logs, evid = os.path.join(base, "logs"), os.path.join(base, "evid")
            os.makedirs(logs)
            with open(os.path.join(logs, "s.jsonl"), "w", encoding="utf-8") as f:
                f.write("\n".join(REGISTRO[:4]) + "\n")
            arq, novos, _ = PR.atualiza_registro(base, evid, [logs])
            self.assertEqual((os.path.basename(arq), novos), ("log_de_prompts_01.md", 2))
            self.assertEqual(PR.atualiza_registro(base, evid, [logs])[0], None)       # nada novo
            with open(os.path.join(logs, "s.jsonl"), "a", encoding="utf-8") as f:
                f.write("\n".join(REGISTRO[4:]) + "\n")
            arq2, novos2, total = PR.atualiza_registro(base, evid, [logs])
            self.assertEqual((os.path.basename(arq2), novos2, total), ("log_de_prompts_02.md", 1, 3))
            texto = _le(arq2)
            self.assertIn("## Prompt 3", texto)
            self.assertIn("~~~~\npode commitar\n~~~~", texto)
            self.assertEqual(len(PR.ids_registrados(evid)), 3)
        finally:
            shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
