"""Simulação do bandejão: python -m exemplos.demo_bandejao"""
from datetime import datetime, timedelta

from aplicacoes.bandejao import Bandejao

T0 = datetime(2026, 11, 24, 12, 0)


def hm(m):
    return T0 + timedelta(minutes=m)


def mostra(b, agora, titulo):
    print(f"\n[{agora:%H:%M}] {titulo}  (tempo médio = {b.tempo_medio.total_seconds() / 60:.1f} min)")
    for c in b.situacao(agora):
        print(f"   {c.posicao + 1}º {c.usuario:5} faltam {c.minutos_restantes:4.1f} min"
              f" -> retirar às {c.hora_retirada:%H:%M}")


def avisa(mudancas):
    for m in mudancas:
        print(f"   * aviso a {m.usuario}: {m.antiga:%H:%M} -> {m.nova:%H:%M} ({m.delta_minutos:+.1f} min)")


b = Bandejao(timedelta(minutes=2))
prev = b.previsao_para_novo_usuario(T0)
print(f"[12:00] quem entrasse agora esperaria {prev.minutos_restantes:.0f} min")
for u in ("ana", "bia", "caio", "duda", "edu"):
    b.entra(u, T0)
mostra(b, T0, "fila formada")

print("\n-- bia desiste às 12:01")
avisa(b.desiste("bia", hm(1)))
mostra(b, hm(1), "após desistência")

print("\n-- prato de ana entregue às 12:06 (previsto 12:02): atraso considerável")
entregue, mud = b.entrega(hm(6))
avisa(mud)
mostra(b, hm(6), "após atraso")

print("\n-- caio não aparece para retirar o prato (12:11)")
ausente, mud = b.nao_compareceu(hm(11))
avisa(mud)
mostra(b, hm(11), "após não comparecimento")
