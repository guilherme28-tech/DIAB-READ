from scripts.treinar_modelos import candidates


def test_grid_otimizado_compara_balanceamento():
    models = candidates(['number_inpatient'], ['age'], profile='otimizado')
    assert len(models) == 3
    assert None in models['Floresta Aleatoria'][1]['modelo__class_weight']
    assert 'balanced_subsample' in models['Floresta Aleatoria'][1]['modelo__class_weight']
    assert None in models['Arvore de Decisao'][1]['modelo__class_weight']
    assert None in models['Regressao Logistica'][1]['modelo__class_weight']


def test_grid_rapido_usa_uma_combinacao():
    models = candidates(['number_inpatient'], ['age'], profile='otimizado', lightweight=True)
    for _, grid in models.values():
        assert all(len(values) == 1 for values in grid.values())
