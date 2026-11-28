from sklearn.model_selection import ParameterGrid
from scripts.treinar_modelos import candidates


def test_acuracia_focada_parametros_e_combinacoes():
    modelos = candidates(["number_inpatient"], ["age"], profile="acuracia_focada")
    esperado = {"Regressao Logistica": 4, "Arvore de Decisao": 8, "Floresta Aleatoria": 16}
    for nome, (pipe, grid) in modelos.items():
        assert len(ParameterGrid(grid)) == esperado[nome]
        for parametros in ParameterGrid(grid):
            # Confere que nenhum nome ou valor de parametro foi digitado errado.
            pipe.set_params(**parametros)


def test_acuracia_focada_modo_rapido():
    modelos = candidates(["number_inpatient"], ["age"], profile="acuracia_focada", lightweight=True)
    assert all(len(ParameterGrid(grid)) == 1 for _, grid in modelos.values())
