#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 4 - QuickSelect detalhado, com medicao de tempo para N = 25, 50, ..., 1000.

    python3 ex04_quickselect.py

Problema: encontrar o k-esimo menor elemento de uma lista (k = 0 e o minimo, k = N // 2 a
mediana) sem ordena-la inteira.

Ideia (Hoare, 1961, "Find"): usa a MESMA particao do QuickSort. Depois de particionar, o pivo esta
na sua posicao definitiva p:
  - se p == k, o pivo e a resposta;
  - se k < p, a resposta esta a esquerda, e a direita e descartada;
  - se k > p, a resposta esta a direita, e a esquerda e descartada.
Diferente do QuickSort, so UM dos lados continua: por isso o custo esperado cai de O(N log N) para
O(N). O pivo e aleatorio, e o "busca de novo em um dos lados" vira um laco (nao precisa de pilha).

Medicao: para cada N, REPETICOES listas aleatorias, cada uma com uma posicao k sorteada; o tempo
registrado e a mediana. Tambem mede, nas mesmas listas, o caminho ingenuo de ordenar com o QuickSort
do exercicio 3 e indexar. Grava resultados/ex04_quickselect.json.
"""
import gc
import json
import os
import platform
import random
import statistics
import sys
import time

from ex03_quicksort import particionar, quicksort, Contado, lista_aleatoria, TAMANHOS

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')
REPETICOES = 301
SEMENTE = 2026

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


def quickselect(a, k):
    """Devolve o k-esimo menor elemento de a (k a partir de 0). Reorganiza a in-place.

    Invariante: o k-esimo menor de a inteira esta sempre em a[ini..fim].
    """
    if not 0 <= k < len(a):
        raise IndexError(f'k = {k} fora de 0..{len(a) - 1}')
    ini, fim = 0, len(a) - 1
    while True:
        if ini == fim:                       # sobrou um elemento: e ele
            return a[ini]
        p = particionar(a, ini, fim)         # pivo aleatorio na posicao final p (Lomuto)
        if k == p:
            return a[p]
        if k < p:
            fim = p - 1                      # descarta a direita (todos > pivo)
        else:
            ini = p + 1                      # descarta a esquerda (todos <= pivo)


def comparacoes(dados, k):
    Contado.total = 0
    quickselect([Contado(x) for x in dados], k)
    return Contado.total


def cronometrar(funcao, dados, k):
    copia = list(dados)
    gc.collect(); gc.disable()
    t0 = time.perf_counter_ns()
    resultado = funcao(copia, k)
    t = time.perf_counter_ns() - t0
    gc.enable()
    return t, resultado


def ordenar_e_indexar(a, k):
    quicksort(a)
    return a[k]


def main():
    random.seed(SEMENTE)
    print(cor(f'QUICKSELECT (pivo aleatorio) | k aleatorio | mediana de {REPETICOES} listas por N', '1;36'))
    print(f'Python {platform.python_version()} | {platform.system()} {platform.release()}\n')

    # Rodadas intercaladas entre os tamanhos (mesmo motivo do exercicio 3).
    ts = {n: [] for n in TAMANHOS}
    to = {n: [] for n in TAMANHOS}
    for rodada in range(REPETICOES):
        for n in TAMANHOS:
            dados = lista_aleatoria(n)
            k = random.randrange(n)                      # elemento aleatorio a buscar
            t, valor = cronometrar(quickselect, dados, k)
            if valor != sorted(dados)[k]:
                raise AssertionError('QuickSelect devolveu o elemento errado')
            ts[n].append(t)
            if rodada < 31:                              # ordenar e indexar: so para comparacao
                to[n].append(cronometrar(ordenar_e_indexar, dados, k)[0])
    tempos = [statistics.median(ts[n]) for n in TAMANHOS]
    ordenando = [statistics.median(to[n]) for n in TAMANHOS]
    comps, exemplos = [], []
    for n in TAMANHOS:
        amostra = [lista_aleatoria(n) for _ in range(41)]
        comps.append(statistics.mean(comparacoes(d, random.randrange(n)) for d in amostra))
        if n in (25, 500, 1000):
            d = lista_aleatoria(n); k = random.randrange(n)
            exemplos.append({'n': n, 'k': k, 'valor': quickselect(list(d), k), 'conferido': sorted(d)[k]})

    cab = f'{"N":>5} {"QuickSelect":>12} {"comp./N":>8} {"ordenar":>10}'
    print(cab + '   |   ' + cab)
    metade = len(TAMANHOS) // 2
    for i in range(metade):
        partes = []
        for idx in (i, i + metade):
            partes.append(f'{TAMANHOS[idx]:>5} {tempos[idx] / 1000:>9.1f} us {comps[idx] / TAMANHOS[idx]:>8.2f}'
                          f' {ordenando[idx] / 1000:>7.0f} us')
        print('   |   '.join(partes))
    print()
    for e in exemplos:
        print(f'Exemplo: N = {e["n"]:>4}, k = {e["k"]:>3} -> {e["valor"]:>7} (sorted(lista)[k] = {e["conferido"]})')
    print(cor('Todas as buscas conferidas contra sorted(lista)[k]: [OK]', '32'))

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex04_quickselect.json'), 'w', encoding='utf-8') as f:
        json.dump({'tamanhos': TAMANHOS, 'repeticoes': REPETICOES, 'tempo_ns': tempos,
                   'comparacoes': comps, 'ordenar_tempo_ns': ordenando, 'exemplos': exemplos,
                   'python': platform.python_version(),
                   'sistema': f'{platform.system()} {platform.release()}'}, f, indent=2)
    print(cor('Resultados gravados em resultados/ex04_quickselect.json', '33'))


if __name__ == '__main__':
    main()
