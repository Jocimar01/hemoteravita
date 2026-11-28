from datetime import date

from app.services.elegibilidade import DoadorElegibilidadeInput, calcular_elegibilidade


def test_doador_elegivel_sem_historico():
    dados = DoadorElegibilidadeInput(
        especie="cao",
        data_nascimento=date(2022, 1, 1),
        peso_kg=28.0,
        ultima_colheita_em=None,
        reprovacoes_recentes=0,
        hoje=date(2026, 11, 27),
    )
    resultado = calcular_elegibilidade(dados)
    assert resultado.elegivel is True
    assert resultado.score == 100


def test_doador_bloqueado_por_intervalo_entre_colheitas():
    dados = DoadorElegibilidadeInput(
        especie="cao",
        data_nascimento=date(2022, 1, 1),
        peso_kg=28.0,
        ultima_colheita_em=date(2026, 11, 1),
        reprovacoes_recentes=0,
        hoje=date(2026, 11, 27),
    )
    resultado = calcular_elegibilidade(dados)
    assert resultado.elegivel is False
    assert any("intervalo mínimo" in m for m in resultado.motivos)
    assert resultado.proxima_data_possivel == date(2027, 1, 30)


def test_doador_bloqueado_por_peso_insuficiente():
    dados = DoadorElegibilidadeInput(
        especie="cao",
        data_nascimento=date(2022, 1, 1),
        peso_kg=15.0,
        ultima_colheita_em=None,
        reprovacoes_recentes=0,
        hoje=date(2026, 11, 27),
    )
    resultado = calcular_elegibilidade(dados)
    assert resultado.elegivel is False
    assert any("peso" in m for m in resultado.motivos)


def test_gato_usa_regras_proprias_de_especie():
    dados = DoadorElegibilidadeInput(
        especie="gato",
        data_nascimento=date(2023, 1, 1),
        peso_kg=4.5,
        ultima_colheita_em=date(2026, 10, 1),
        reprovacoes_recentes=0,
        hoje=date(2026, 11, 27),
    )
    resultado = calcular_elegibilidade(dados)
    # 2026-10-01 -> 2026-11-27 = 57 dias; mínimo para gato é 60 dias -> ainda bloqueado
    assert resultado.elegivel is False
    assert any("intervalo mínimo" in m for m in resultado.motivos)
