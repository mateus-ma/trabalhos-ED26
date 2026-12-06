import unittest
from datetime import datetime, timedelta

from aplicacoes.bandejao import Bandejao
from estruturas import (ChaveNaoEncontradaError, EstruturaCheiaError,
                        EstruturaVaziaError, Fila)

T0 = datetime(2026, 11, 24, 12, 0)


def hm(minutos):
    return T0 + timedelta(minutes=minutos)


class TesteBandejao(unittest.TestCase):
    def setUp(self):
        self.b = Bandejao(timedelta(minutes=2))          # tolerância padrão: 2 min
        for u in ("ana", "bia", "caio"):
            self.b.entra(u, T0, nome=u.title())

    def test_usa_fila_simples(self):
        self.assertIsInstance(self.b.fila, Fila)

    def test_previsao_para_quem_ainda_nao_entrou(self):
        vazio = Bandejao(timedelta(minutes=2))
        p = vazio.previsao_para_novo_usuario(T0)
        self.assertEqual((p.posicao, p.minutos_restantes), (0, 2))     # fila vazia: 1 prato
        p = self.b.previsao_para_novo_usuario(T0)
        self.assertEqual((p.posicao, p.minutos_restantes), (3, 8))     # 3 na frente + o seu
        self.assertEqual(p.hora_retirada, hm(8))
        self.assertEqual(len(self.b.fila), 3)                           # só consultou

    def test_contador_regressivo(self):
        c = self.b.contador("bia", T0)
        self.assertEqual((c.posicao, c.minutos_restantes), (1, 4))
        self.assertEqual((c.hora_atual, c.hora_retirada), (T0, hm(4)))
        c = self.b.contador("bia", hm(1))
        self.assertEqual(c.minutos_restantes, 3)                        # regressivo
        self.assertEqual(c.hora_retirada, hm(4))                        # hora de retirada estável
        self.assertEqual(self.b.contador("ana", hm(5)).minutos_restantes, 0)   # nunca negativo

    def test_situacao_e_usuario_inexistente(self):
        self.assertEqual([c.usuario for c in self.b.situacao(T0)], ["ana", "bia", "caio"])
        with self.assertRaises(ChaveNaoEncontradaError):
            self.b.contador("zeca", T0)
        with self.assertRaises(ValueError):
            self.b.entra("ana", T0)                                      # duplicado

    def test_desistencia_no_meio_atualiza_quem_vem_depois(self):
        mudancas = self.b.desiste("bia", hm(1))
        self.assertEqual([(m.usuario, m.delta_minutos) for m in mudancas], [("caio", -2.0)])
        self.assertEqual(self.b.contador("caio", hm(1)).hora_retirada, hm(4))
        self.assertEqual(self.b.contador("ana", hm(1)).hora_retirada, hm(2))   # antes dela: igual

    def test_desistencia_do_ultimo_nao_afeta_ninguem(self):
        self.assertEqual(self.b.desiste("caio", hm(1)), [])

    def test_desistencia_da_frente_reaproveita_o_prato_em_preparo(self):
        mudancas = self.b.desiste("ana", hm(1))
        self.assertEqual({m.usuario: m.delta_minutos for m in mudancas},
                         {"bia": -2.0, "caio": -2.0})
        self.assertEqual(self.b.contador("bia", hm(1)).hora_retirada, hm(2))

    def test_desistencia_invalida(self):
        with self.assertRaises(ChaveNaoEncontradaError):
            self.b.desiste("zeca", T0)

    def test_entrega_no_horario_nao_muda_previsoes(self):
        entregue, mudancas = self.b.entrega(hm(2))
        self.assertEqual(entregue.usuario, "ana")
        self.assertEqual(mudancas, [])
        self.assertEqual(self.b.tempo_medio, timedelta(minutes=2))
        self.assertEqual(self.b.contador("bia", hm(2)).hora_retirada, hm(4))

    def test_entrega_dentro_da_tolerancia_nao_recalibra(self):
        self.b.entrega(hm(3.5))                                          # 1,5 min de atraso < 2
        self.assertEqual(self.b.tempo_medio, timedelta(minutes=2))
        self.assertEqual(self.b.contador("bia", hm(3.5)).hora_retirada, hm(5.5))  # mas propaga o atraso

    def test_atraso_consideravel_aumenta_previsoes(self):
        entregue, mudancas = self.b.entrega(hm(6))                       # prevista 12:02, real 12:06
        self.assertEqual(self.b.tempo_medio, timedelta(minutes=4))       # (2 + 6) / 2
        d = {m.usuario: m.delta_minutos for m in mudancas}
        self.assertEqual(d, {"bia": 6.0, "caio": 8.0})                   # vs. 12:04 e 12:06 informados antes
        self.assertEqual(self.b.contador("bia", hm(6)).hora_retirada, hm(10))
        self.assertEqual(self.b.contador("caio", hm(6)).hora_retirada, hm(14))

    def test_aviso_compara_com_a_ultima_previsao_informada(self):
        """Regressão: 'antiga' era recalculada com o relógio atual em vez de
        ser a previsão que o usuário viu (12:04, após a desistência de bia)."""
        self.b.desiste("bia", hm(1))                    # caio: 12:06 -> 12:04
        _, mudancas = self.b.entrega(hm(6))             # atraso de 4 min
        caio = next(m for m in mudancas if m.usuario == "caio")
        self.assertEqual((caio.antiga, caio.nova), (hm(4), hm(10)))
        _, outras = self.b.entrega(hm(10))              # no horário novo: nada a avisar
        self.assertEqual(outras, [])

    def test_adiantamento_consideravel_reduz_previsoes(self):
        b = Bandejao(timedelta(minutes=6))
        for u in ("ana", "bia", "caio"):
            b.entra(u, T0)
        entregue, mudancas = b.entrega(hm(2))                            # prevista 12:06, real 12:02
        self.assertEqual(b.tempo_medio, timedelta(minutes=4))            # (6 + 2) / 2
        self.assertTrue(all(m.delta_minutos < 0 for m in mudancas))
        self.assertEqual(b.contador("bia", hm(2)).hora_retirada, hm(6))

    def test_nao_comparecimento_adianta_todos_os_demais(self):
        ausente, mudancas = self.b.nao_compareceu(hm(3))                 # prato de ana pronto desde 12:02
        self.assertEqual(ausente.usuario, "ana")
        c = self.b.contador("bia", hm(3))
        self.assertEqual((c.posicao, c.minutos_restantes), (0, 0))       # bia assume o prato agora
        self.assertEqual(self.b.contador("caio", hm(3)).hora_retirada, hm(5))
        self.assertTrue(all(m.delta_minutos < 0 for m in mudancas))
        self.assertEqual(len(mudancas), 2)

    def test_nao_comparecimento_antes_de_o_prato_ficar_pronto(self):
        with self.assertRaises(ValueError):
            self.b.nao_compareceu(hm(1))
        with self.assertRaises(EstruturaVaziaError):
            Bandejao().nao_compareceu(T0)

    def test_entrega_com_fila_vazia(self):
        with self.assertRaises(EstruturaVaziaError):
            Bandejao().entrega(T0)

    def test_fila_esvazia_e_recomeca(self):
        for t in (2, 4, 6):
            self.b.entrega(hm(t))
        self.assertTrue(self.b.fila.esta_vazia())
        c = self.b.entra("duda", hm(10))
        self.assertEqual(c.hora_retirada, hm(12))

    def test_novo_usuario_depois_de_atraso_considera_a_demora(self):
        self.b.entrega(hm(6))                                            # tempo médio vira 4 min
        p = self.b.previsao_para_novo_usuario(hm(6))
        self.assertEqual(p.posicao, 2)
        self.assertEqual(p.hora_retirada, hm(6) + timedelta(minutes=4) * 3)

    def test_capacidade_da_fila(self):
        b = Bandejao(capacidade=1)
        b.entra("a", T0)
        with self.assertRaises(EstruturaCheiaError):
            b.entra("b", T0)

    def test_alfa_invalido(self):
        with self.assertRaises(ValueError):
            Bandejao(alfa=0)

    def test_simulacao_completa_mantem_consistencia(self):
        """Eventos variados: previsões nunca ficam no passado e a ordem é preservada."""
        b = Bandejao(timedelta(minutes=2))
        agora = T0
        for i in range(10):
            b.entra(f"u{i}", agora)
        eventos = [("entrega", 2), ("desiste", "u5"), ("entrega", 5), ("nao", 9),
                   ("desiste", "u9"), ("entrega", 12)]
        for tipo, arg in eventos:
            if tipo == "entrega":
                agora = hm(arg); b.entrega(agora)
            elif tipo == "desiste":
                b.desiste(arg, agora)
            else:
                agora = hm(arg); b.nao_compareceu(agora)
            horas = [c.hora_retirada for c in b.situacao(agora)]
            self.assertEqual(horas, sorted(horas))
            self.assertTrue(all(h >= agora for h in horas))


if __name__ == "__main__":
    unittest.main()
