from math import ceil

def slots_iniciais(tarefas_por_minuto, duracao_segundos, utilizacao_alvo=0.7):
    if tarefas_por_minuto < 0 or duracao_segundos < 0:
        raise ValueError("Carga nao pode ser negativa")
    if not 0 < utilizacao_alvo < 1:
        raise ValueError("Utilizacao deve estar entre zero e um")
    return ceil(tarefas_por_minuto * duracao_segundos / 60 / utilizacao_alvo)

if __name__ == "__main__":
    print({"slots_iniciais": slots_iniciais(5, 90)})
