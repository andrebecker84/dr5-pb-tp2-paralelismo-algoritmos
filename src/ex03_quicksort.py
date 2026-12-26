#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 3 - QuickSort detalhado, com medicao de tempo para N = 25, 50, ..., 1000.

    python3 ex03_quicksort.py

Ideia (dividir e conquistar, Hoare, 1962):
  1. Escolhe um elemento, o PIVO.
  2. PARTICIONA a lista: os menores ou iguais ao pivo vao para a esquerda, os maiores para a
     direita, e o pivo cai na sua posicao definitiva p.
  3. Ordena recursivamente a parte esquerda (ini..p-1) e a direita (p+1..fim). Nao ha etapa de
     combinacao: ordenadas as duas partes, a lista inteira esta ordenada.

Escolhas desta implementacao:
  - particao de Lomuto (CORMEN et al., 2012, cap. 7), uma passada da esquerda para a direita;
  - pivo ALEATORIO: nenhuma entrada fixa (por exemplo, lista ja ordenada) provoca o pior caso de
    forma sistematica; tempo esperado O(N log N) com chaves distintas (todas iguais: O(N^2));
  - recursao so na parte MENOR e laco na maior (eliminacao da recursao de cauda): a pilha de
    chamadas fica com profundidade O(log N) mesmo no pior caso.

Medicao: para cada N, REPETICOES listas aleatorias novas; o tempo registrado e a mediana. Uma
passada separada conta as comparacoes (instrumentar o codigo cronometrado o deixaria mais lento).
O pior caso (pivo fixo no ultimo elemento, lista ja ordenada) e medido para comparacao.
Grava resultados/ex03_quicksort.json.
"""
import gc
import json
import os
import platform
import random
import statistics
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')
TAMANHOS = list(range(25, 1001, 25))        # 25, 50, 75, ..., 975, 1000 (40 tamanhos)
REPETICOES = 101                            # listas aleatorias por tamanho; registra a mediana
REPETICOES_PIOR = 15
SEMENTE = 2026

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


# ------------------------------------------------------------------ algoritmo
def particionar(a, ini, fim, pivo_aleatorio=True):
    """Particao de Lomuto em a[ini..fim] (inclusive). Devolve a posicao final do pivo.

    Invariante durante o laco (j percorre ini..fim-1):
        a[ini..i]    <= pivo        (regiao dos menores ou iguais)
        a[i+1..j-1]  >  pivo        (regiao dos maiores)
        a[j..fim-1]  ainda nao examinados;  a[fim] = pivo
    Cada elemento e comparado UMA vez com o pivo: (fim - ini) comparacoes, ou seja, Theta(n).
    """
    if pivo_aleatorio:
        k = random.randint(ini, fim)                  # sorteia o pivo e o leva para o fim
        a[k], a[fim] = a[fim], a[k]
    pivo = a[fim]
    i = ini - 1                                       # fim da regiao dos menores ou iguais
    for j in range(ini, fim):
        if a[j] <= pivo:                              # a[j] pertence a esquerda:
            i += 1                                    #   cresce a regiao e
            a[i], a[j] = a[j], a[i]                   #   traz a[j] para dentro dela
    a[i + 1], a[fim] = a[fim], a[i + 1]               # pivo entre as duas regioes
    return i + 1


def quicksort(a, ini=0, fim=None, pivo_aleatorio=True):
    """Ordena a lista a in-place, entre os indices ini e fim (inclusive)."""
    if fim is None:
        fim = len(a) - 1
    while ini < fim:                                  # caso base: 0 ou 1 elemento ja esta ordenado
        p = particionar(a, ini, fim, pivo_aleatorio)
        # Recursao na parte menor, laco na maior: cada chamada recursiva recebe no maximo metade dos
        # elementos, entao a profundidade da pilha nunca passa de log2(N).
        if p - ini < fim - p:
            quicksort(a, ini, p - 1, pivo_aleatorio)
            ini = p + 1
        else:
            quicksort(a, p + 1, fim, pivo_aleatorio)
            fim = p - 1


# ------------------------------------------------------------------ contagem de comparacoes
class Contado:
    """Numero que conta as comparacoes feitas com ele: mede o trabalho sem tocar no algoritmo."""
    __slots__ = ('v',)
    total = 0

    def __init__(self, v):
        self.v = v

    def __le__(self, outro):
        Contado.total += 1
        return self.v <= outro.v


def comparacoes_esperadas(n):
    """Media exata de comparacoes do QuickSort com pivo aleatorio: 2(n+1)H_n - 4n ~ 1,39 n log2 n,
    com H_n = 1 + 1/2 + ... + 1/n (KNUTH, 1998, secao 5.2.2)."""
    h = sum(1 / k for k in range(1, n + 1))
    return 2 * (n + 1) * h - 4 * n


def comparacoes(dados, pivo_aleatorio=True):
    Contado.total = 0
    quicksort([Contado(x) for x in dados], pivo_aleatorio=pivo_aleatorio)
    return Contado.total


# ------------------------------------------------------------------ medicao
def lista_aleatoria(n):
    return [random.randint(0, 1_000_000) for _ in range(n)]


def cronometrar(dados, pivo_aleatorio=True):
    copia = list(dados)
    gc.collect(); gc.disable()
    t0 = time.perf_counter_ns()
    quicksort(copia, pivo_aleatorio=pivo_aleatorio)
    t = time.perf_counter_ns() - t0
    gc.enable()
    if copia != sorted(dados):
        raise AssertionError('QuickSort nao ordenou corretamente')
    return t


def main():
    random.seed(SEMENTE)
    print(cor(f'QUICKSORT (Lomuto, pivo aleatorio) | mediana de {REPETICOES} listas aleatorias por N', '1;36'))
    print(f'Python {platform.python_version()} | {platform.system()} {platform.release()}\n')

    # Rodadas intercaladas: cada rodada passa por todos os tamanhos. Uma lentidao passageira da
    # maquina (outro processo, troca de nucleo) se espalha por todos os N em vez de cair num so.
    amostras = {n: [] for n in TAMANHOS}
    amostras_pior = {n: [] for n in TAMANHOS}
    for rodada in range(REPETICOES):
        for n in TAMANHOS:
            amostras[n].append(cronometrar(lista_aleatoria(n)))
            if rodada < REPETICOES_PIOR:                  # pior caso do pivo fixo: lista ja ordenada
                amostras_pior[n].append(cronometrar(sorted(lista_aleatoria(n)), False))
    medio = [statistics.median(amostras[n]) for n in TAMANHOS]
    pior = [statistics.median(amostras_pior[n]) for n in TAMANHOS]
    comps = [statistics.mean(comparacoes(lista_aleatoria(n)) for _ in range(21)) for n in TAMANHOS]
    comps_pior = [comparacoes(sorted(lista_aleatoria(n)), False) for n in TAMANHOS]

    # tabela em duas colunas para caber em uma tela
    cab = f'{"N":>5} {"tempo":>10} {"comp.":>7} {"pior caso":>11}'
    print(cab + '   |   ' + cab)
    metade = len(TAMANHOS) // 2
    for k in range(metade):
        partes = []
        for idx in (k, k + metade):
            partes.append(f'{TAMANHOS[idx]:>5} {medio[idx] / 1000:>7.1f} us {comps[idx]:>7.0f} '
                          f'{pior[idx] / 1000:>8.0f} us')
        print('   |   '.join(partes))
    n = TAMANHOS[-1]
    print(f'\nN = {n}: {comps[-1]:.0f} comparacoes no caso medio (esperado 2(N+1)H_N - 4N = '
          f'{comparacoes_esperadas(n):.0f}), {comps_pior[-1]} no pior caso (N(N-1)/2 = {n * (n - 1) // 2})')
    print(cor('Todas as execucoes conferidas contra sorted(): [OK]', '32'))

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex03_quicksort.json'), 'w', encoding='utf-8') as f:
        json.dump({'tamanhos': TAMANHOS, 'repeticoes': REPETICOES, 'tempo_ns': medio,
                   'comparacoes': comps, 'pior_tempo_ns': pior, 'pior_comparacoes': comps_pior,
                   'repeticoes_pior': REPETICOES_PIOR, 'python': platform.python_version(),
                   'sistema': f'{platform.system()} {platform.release()}'}, f, indent=2)
    print(cor('Resultados gravados em resultados/ex03_quicksort.json', '33'))


if __name__ == '__main__':
    main()
