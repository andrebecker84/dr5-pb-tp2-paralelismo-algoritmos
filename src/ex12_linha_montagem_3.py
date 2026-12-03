#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 12 - linha de montagem com TRES linhas, solucao recursiva (generalizada para L linhas).

    python3 ex12_linha_montagem_3.py [--semente N]

Com mais de duas linhas, "transferir para a outra linha" deixa de ter um unico destino. O modelo
adotado da a cada par de linhas o seu proprio custo:
    t[k][i][j]  tempo para levar a peca da linha k para a linha i (k != i) depois da estacao S(k,j)
Sao L(L - 1) = 6 custos de transferencia por estacao, todos aleatorios em 1..10. (O caso de custo
unico por linha de origem, t[k][j] para qualquer destino, e o caso particular t[k][i][j] = t[k][j].)

Recorrencia, f(i, j) = menor tempo para sair de S(i,j):
    f(i, 1) = e[i] + a[i][1]
    f(i, j) = a[i][j] + min sobre k = 1..L de ( f(k, j-1) + (0 se k = i, senao t[k][i][j-1]) )
    f*      = min sobre i de ( f(i, n) + x[i] )
Com L = 2 ela e exatamente a do exercicio 11 (o programa confere isso).

Custo: na recursao direta cada f(i, j) chama as L funcoes da estacao anterior, e a arvore tem
L(L^n - 1)/(L - 1) chamadas: O(L^n), 3^20 ~ 3,5 bilhoes para n = 20, impraticavel. Ha so L*n
subproblemas distintos, cada um com L candidatos: memoizada e tabela custam O(L^2 n).
A recursiva e medida ate n = N_RECURSIVA_MAX e o tempo para n = 20 e extrapolado pelo fator L.
"""
import itertools
import json
import os
import random
import sys
import time

from ex11_linha_montagem import (gerar_instancia as gerar_instancia_2, resolver_tabela as tabela_2,
                                 imprimir_instancia, imprimir_rota, cor)

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')
N = 20
L = 3
N_RECURSIVA_MAX = 13            # 3 * (3^13 - 1) / 2 = 2,4 milhoes de chamadas
SEMENTE = 2026


def gerar_instancia(n, linhas=L, rng=random):
    return {
        'n': n,
        'e': [rng.randint(1, 10) for _ in range(linhas)],
        'x': [rng.randint(1, 10) for _ in range(linhas)],
        'a': [[rng.randint(1, 20) for _ in range(n)] for _ in range(linhas)],
        't': [[[rng.randint(1, 10) if k != i else 0 for _ in range(n - 1)] for k in range(linhas)]
              for i in range(linhas)],
    }


def transf(inst, k, i, j):
    """Custo de ir da linha k para a linha i depois da estacao j (0 se continua na mesma linha)."""
    return 0 if k == i else inst['t'][k][i][j]


def custo_da_rota(inst, rota):
    e, a, x = inst['e'], inst['a'], inst['x']
    total = e[rota[0]] + a[rota[0]][0]
    for j in range(1, len(rota)):
        total += transf(inst, rota[j - 1], rota[j], j - 1) + a[rota[j]][j]
    return total + x[rota[-1]]


chamadas = 0


def f_recursiva(inst, i, j):
    """(menor tempo para sair de S(i,j), rota). Recursao direta: chama as L funcoes de j - 1."""
    global chamadas
    chamadas += 1
    if j == 0:
        return inst['e'][i] + inst['a'][i][0], (i,)
    melhor = None
    for k in range(len(inst['e'])):                   # de qual linha a peca veio
        tempo, rota = f_recursiva(inst, k, j - 1)
        tempo += transf(inst, k, i, j - 1)
        if melhor is None or tempo < melhor[0]:
            melhor = (tempo, rota)
    return melhor[0] + inst['a'][i][j], melhor[1] + (i,)


def resolver_recursiva(inst):
    n, x = inst['n'], inst['x']
    return min(((lambda r: (r[0] + x[i], r[1]))(f_recursiva(inst, i, n - 1)) for i in range(len(x))),
               key=lambda c: c[0])


def resolver_memoizada(inst):
    n, x, linhas = inst['n'], inst['x'], len(inst['x'])
    memo = {}

    def f(i, j):
        global chamadas
        chamadas += 1
        if (i, j) not in memo:
            if j == 0:
                memo[(i, j)] = (inst['e'][i] + inst['a'][i][0], (i,))
            else:
                candidatos = []
                for k in range(linhas):
                    tempo, rota = f(k, j - 1)
                    candidatos.append((tempo + transf(inst, k, i, j - 1), rota))
                tempo, rota = min(candidatos, key=lambda c: c[0])
                memo[(i, j)] = (tempo + inst['a'][i][j], rota + (i,))
        return memo[(i, j)]

    fins = [f(i, n - 1) for i in range(linhas)]
    return min(((fins[i][0] + x[i], fins[i][1]) for i in range(linhas)), key=lambda c: c[0])


def resolver_tabela(inst):
    """De baixo para cima: f[i][j] coluna a coluna e l[i][j] para reconstruir a rota."""
    n, e, a, x, linhas = inst['n'], inst['e'], inst['a'], inst['x'], len(inst['x'])
    f = [[0] * n for _ in range(linhas)]
    l = [[0] * n for _ in range(linhas)]
    for i in range(linhas):
        f[i][0] = e[i] + a[i][0]
    for j in range(1, n):
        for i in range(linhas):
            k = min(range(linhas), key=lambda k: f[k][j - 1] + transf(inst, k, i, j - 1))
            f[i][j] = f[k][j - 1] + transf(inst, k, i, j - 1) + a[i][j]
            l[i][j] = k
    fim = min(range(linhas), key=lambda i: f[i][n - 1] + x[i])
    rota = [fim]
    for j in range(n - 1, 0, -1):
        rota.append(l[rota[-1]][j])
    return f[fim][n - 1] + x[fim], tuple(reversed(rota))


def forca_bruta(inst):
    return min(custo_da_rota(inst, r) for r in itertools.product(range(len(inst['x'])), repeat=inst['n']))


def recorte(inst, n):
    return {'n': n, 'e': inst['e'], 'x': inst['x'], 'a': [l[:n] for l in inst['a']],
            't': [[l[:n - 1] for l in m] for m in inst['t']]}


def medir(resolver, inst):
    global chamadas
    chamadas = 0
    t0 = time.perf_counter()
    r = resolver(inst)
    return r, chamadas, time.perf_counter() - t0


def main():
    semente = int(sys.argv[sys.argv.index('--semente') + 1]) if '--semente' in sys.argv else SEMENTE
    rng = random.Random(semente)
    inst = gerar_instancia(N, L, rng)

    print(cor(f'LINHA DE MONTAGEM | {L} linhas x {N} estacoes | custos aleatorios (semente {semente})', '1;36'))
    imprimir_instancia(inst, L)

    (tm, rm), cm, sm = medir(resolver_memoizada, inst)
    (tt, rt), _, st = medir(resolver_tabela, inst)
    assert tm == tt == custo_da_rota(inst, rm) == custo_da_rota(inst, rt)
    print(cor(f'\nTempo minimo de montagem f* = {tm}', '1;32'))
    imprimir_rota(rm, L)

    # recursiva direta: viavel so para n pequeno; mede ate N_RECURSIVA_MAX e confere com a memoizada
    print(cor(f'\nCrescimento com n (a recursiva so ate n = {N_RECURSIVA_MAX})', '1;36'))
    print(f'{"n":>3} {"recursiva: chamadas":>21} {"tempo":>11} {"memoizada: chamadas":>21} {"tempo":>10}')
    crescimento = []
    for n in range(1, N + 1):
        sub = recorte(inst, n)
        (v2, _), c2, s2 = medir(resolver_memoizada, sub)
        linha = {'n': n, 'memoizada_chamadas': c2, 'memoizada_s': s2, 'f': v2}
        if n <= N_RECURSIVA_MAX:
            (v1, _), c1, s1 = medir(resolver_recursiva, sub)
            assert v1 == v2
            linha.update(recursiva_chamadas=c1, recursiva_s=s1)
        crescimento.append(linha)
        if n <= N_RECURSIVA_MAX and (n % 3 == 1 or n == N_RECURSIVA_MAX) or n == N:
            rc = f'{linha["recursiva_chamadas"]:>21,}'.replace(',', '.') if 'recursiva_s' in linha else f'{"-":>21}'
            rs = f'{linha["recursiva_s"] * 1000:>8.1f} ms' if 'recursiva_s' in linha else f'{"-":>11}'
            print(f'{n:>3} {rc} {rs} {c2:>21} {s2 * 1000:>7.3f} ms')

    ultimo = crescimento[N_RECURSIVA_MAX - 1]
    estimativa = ultimo['recursiva_s'] * L ** (N - N_RECURSIVA_MAX)
    chamadas_20 = L * (L ** N - 1) // (L - 1)
    milhar = f'{chamadas_20:,}'.replace(',', '.')
    print(f'n = {N}: a recursiva faria {milhar} chamadas, cerca de {estimativa / 60:.0f} min '
          f'(x{L} por estacao a partir de n = {N_RECURSIVA_MAX}).')
    print(f'Memoizada e tabela resolvem n = {N} em {sm * 1000:.2f} ms e {st * 1000:.2f} ms.')

    # conferencias: forca bruta (3^n rotas) e caso L = 2 igual ao exercicio 11
    for _ in range(150):
        pequena = gerar_instancia(rng.randint(1, 7), L, rng)
        assert resolver_recursiva(pequena)[0] == resolver_tabela(pequena)[0] == forca_bruta(pequena)
    for _ in range(100):
        dois = gerar_instancia_2(rng.randint(2, 20), 2, rng)
        como_3 = dict(dois, t=[[[0] * (dois['n'] - 1), dois['t'][0]], [dois['t'][1], [0] * (dois['n'] - 1)]])
        assert resolver_tabela(como_3)[0] == tabela_2(dois)[0]
    print(cor('Conferido: recursiva = memoizada = tabela = forca bruta (150 instancias, n <= 7) '
              'e, com L = 2, igual ao exercicio 11 (100 instancias) [OK]', '32'))

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex12_linha_montagem_3.json'), 'w', encoding='utf-8') as f:
        json.dump({'semente': semente, 'linhas': L, 'instancia': inst, 'f_estrela': tm,
                   'rota': [r + 1 for r in rm], 'tempo_s': {'memoizada': sm, 'tabela': st},
                   'n_recursiva_max': N_RECURSIVA_MAX, 'estimativa_recursiva_20_s': estimativa,
                   'chamadas_recursiva_20': chamadas_20, 'crescimento': crescimento,
                   'python': sys.version.split()[0]}, f, indent=1)
    print(cor('Resultados gravados em resultados/ex12_linha_montagem_3.json', '33'))


if __name__ == '__main__':
    main()
