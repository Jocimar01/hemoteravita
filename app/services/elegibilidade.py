"""Score de elegibilidade do doador (RF4 — módulo "surpresa").

Regras adotadas (documentadas aqui para serem auditáveis e ajustáveis sem
mexer no código que as usa — decisão: constantes nomeadas, não números
mágicos espalhados):

  • Intervalo mínimo entre colheitas: 90 dias (cão) / 60 dias (gato) —
    valores de referência veterinária comuns para doação canina/felina;
    a confirmar com a equipa clínica da Hemoteravita antes de produção.
  • Idade mínima: 1 ano. Idade máxima: 8 anos (cão) / 9 anos (gato).
  • Peso mínimo: 25 kg (cão) / 4 kg (gato).
  • Histórico de reprovação em testagem nas últimas 2 colheitas reduz o
    score e pode bloquear o agendamento.

Risco mitigado: agendar uma colheita que coloque o animal em risco de
saúde, ou que produza uma bolsa que terá de ser descartada.
Custo: lógica adicional e testável (ver tests/unit/test_elegibilidade.py);
considerado aceitável dado o risco evitado.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

INTERVALO_MIN_DIAS = {"cao": 90, "gato": 60}
IDADE_MIN_ANOS = 1
IDADE_MAX_ANOS = {"cao": 8, "gato": 9}
PESO_MIN_KG = {"cao": 25.0, "gato": 4.0}


@dataclass(frozen=True)
class DoadorElegibilidadeInput:
    especie: str
    data_nascimento: date
    peso_kg: float
    ultima_colheita_em: date | None
    reprovacoes_recentes: int  # reprovações em testagem nas últimas colheitas
    hoje: date


@dataclass(frozen=True)
class ResultadoElegibilidade:
    elegivel: bool
    score: int
    motivos: list[str]
    proxima_data_possivel: date | None


def _idade_anos(nascimento: date, hoje: date) -> float:
    return (hoje - nascimento).days / 365.25


def calcular_elegibilidade(dados: DoadorElegibilidadeInput) -> ResultadoElegibilidade:
    motivos: list[str] = []
    score = 100
    bloqueios: list[str] = []

    idade = _idade_anos(dados.data_nascimento, dados.hoje)
    idade_max = IDADE_MAX_ANOS.get(dados.especie, 8)
    if idade < IDADE_MIN_ANOS:
        bloqueios.append(f"idade ({idade:.1f} anos) abaixo do mínimo ({IDADE_MIN_ANOS} ano)")
    elif idade > idade_max:
        bloqueios.append(f"idade ({idade:.1f} anos) acima do máximo recomendado ({idade_max} anos)")
        score -= 30

    peso_min = PESO_MIN_KG.get(dados.especie, 25.0)
    if dados.peso_kg < peso_min:
        bloqueios.append(f"peso ({dados.peso_kg} kg) abaixo do mínimo ({peso_min} kg)")

    proxima_data_possivel: date | None = None
    intervalo_dias = INTERVALO_MIN_DIAS.get(dados.especie, 90)
    if dados.ultima_colheita_em is not None:
        proxima_data_possivel = dados.ultima_colheita_em + timedelta(days=intervalo_dias)
        if dados.hoje < proxima_data_possivel:
            dias_restantes = (proxima_data_possivel - dados.hoje).days
            bloqueios.append(
                f"intervalo mínimo entre colheitas não cumprido ({dias_restantes} dias em falta)"
            )

    if dados.reprovacoes_recentes >= 2:
        bloqueios.append("duas ou mais reprovações em testagem nas colheitas recentes")
        score -= 40
    elif dados.reprovacoes_recentes == 1:
        score -= 15
        motivos.append("uma reprovação recente em testagem — monitorizar")

    score = max(0, min(100, score))
    elegivel = not bloqueios

    if bloqueios:
        motivos = bloqueios + motivos
    elif not motivos:
        motivos.append("todos os critérios cumpridos")

    return ResultadoElegibilidade(
        elegivel=elegivel,
        score=score,
        motivos=motivos,
        proxima_data_possivel=proxima_data_possivel,
    )
