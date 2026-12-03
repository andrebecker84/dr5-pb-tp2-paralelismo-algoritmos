#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 11 - problema classico da linha de montagem (duas linhas), solucao recursiva.

    python3 ex11_linha_montagem.py [--semente N]

Notacao (CORMEN et al., 2012, secao 15.1), linhas i = 1, 2 e estacoes j = 1..n:
    e[i]    tempo de entrada na linha i          a[i][j] tempo de montagem na estacao S(i,j)
    x[i]    tempo de saida da linha i            t[i][j] tempo de transferencia para a OUTRA linha
                                                         depois da estacao S(i,j)  (j = 1..n-1)

Subestrutura otima: o caminho mais rapido ate S(1,j) passa, logo antes, OU por S(1,j-1) (sem
transferencia) OU por S(2,j-1) (com a transferencia t[2][j-1]); e o trecho ate essa estacao anterior
tem de ser, ele mesmo, o mais rapido (senao trocariamos por um mais rapido e o total cairia).
Dai a recorrencia, com f(i, j) = menor tempo para o chassi sair de S(i,j):

    f(i, 1) = e[i] + a[i][1]
    f(1, j) = min( f(1, j-1) + a[1][j],   f(2, j-1) + t[2][j-1] + a[1][j] )       j >= 2
    f(2, j) = min( f(2, j-1) + a[2][j],   f(1, j-1) + t[1][j-1] + a[2][j] )
    f*      = min( f(1, n) + x[1],   f(2, n) + x[2] )

Tres implementacoes da MESMA recorrencia:
  1. recursiva    : traducao direta. Cada f(i, j) chama f(1, j-1) e f(2, j-1), e esses subproblemas
                    se repetem: a arvore de chamadas tem 2^(n+1) - 2 nos. O(2^n).
  2. memoizada    : a mesma funcao recursiva, guardando cada f(i, j) na primeira vez em que e
                    calculado. So existem 2n subproblemas distintos: O(n) tempo e memoria.
  3. tabela (PD)  : programacao dinamica de baixo para cima (FASTEST-WAY do livro), j = 1..n, com a
                    tabela l[i][j] da linha anterior usada para reconstruir as estacoes. O(n).
Todas devolvem o tempo minimo e a rota (a linha escolhida em cada estacao), e o programa confere
que coincidem, inclusive contra a forca bruta (todas as 2^n rotas) em instancias pequenas.
"""
import itertools
import json
import os
import random
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')
N = 20
SEMENTE = 2026

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


# ------------------------------------------------------------------ instancia
def gerar_instancia(n, linhas=2, rng=random):
    """Custos aleatorios nos limites do enunciado. Indices a partir de 0 no codigo; a impressao e
    os textos usam a numeracao do livro (linha 1, estacao 1).
        e[i], x[i]  em 1..10      a[i][j] em 1..20      t[i][j] em 1..10 (j = 0..n-2)"""
    return {
        'n': n,
        'e': [rng.randint(1, 10) for _ in range(linhas)],
        'x': [rng.randint(1, 10) for _ in range(linhas)],
        'a': [[rng.randint(1, 20) for _ in range(n)] for _ in range(linhas)],
        't': [[rng.randint(1, 10) for _ in range(n - 1)] for _ in range(linhas)],
    }


def custo_da_rota(inst, rota):
    """Tempo total de uma rota (linha de cada estacao), somado diretamente: confere as solucoes."""
    e, a, t, x = inst['e'], inst['a'], inst['t'], inst['x']
    total = e[rota[0]] + a[rota[0]][0]
    for j in range(1, len(rota)):
        if rota[j] != rota[j - 1]:
            total += t[rota[j - 1]][j - 1]
        total += a[rota[j]][j]
    return total + x[rota[-1]]


# ------------------------------------------------------------------ 1. recursiva
chamadas = 0


def f_recursiva(inst, i, j):
    """(tempo minimo para sair de S(i,j), rota ate ela). Recursao direta, sem memoria."""
    global chamadas
    chamadas += 1
    e, a, t = inst['e'], inst['a'], inst['t']
    if j == 0:                                            # caso base: primeira estacao
        return e[i] + a[i][0], (i,)
    outra = 1 - i
    mesma_tempo, mesma_rota = f_recursiva(inst, i, j - 1)       # vem da mesma linha
    troca_tempo, troca_rota = f_recursiva(inst, outra, j - 1)   # vem da outra, com transferencia
    mesma_tempo += a[i][j]
    troca_tempo += t[outra][j - 1] + a[i][j]
    if mesma_tempo <= troca_tempo:
        return mesma_tempo, mesma_rota + (i,)
    return troca_tempo, troca_rota + (i,)


def resolver_recursiva(inst):
    n, x = inst['n'], inst['x']
    candidatos = []
    for i in (0, 1):
        tempo, rota = f_recursiva(inst, i, n - 1)
        candidatos.append((tempo + x[i], rota))
    return min(candidatos, key=lambda c: c[0])


# ------------------------------------------------------------------ 2. memoizada
def resolver_memoizada(inst):
    """Mesma recorrencia, com memo[(i, j)] guardando cada subproblema ja resolvido."""
    e, a, t, x, n = inst['e'], inst['a'], inst['t'], inst['x'], inst['n']
    memo = {}

    def f(i, j):
        global chamadas
        chamadas += 1
        if (i, j) in memo:
            return memo[(i, j)]
        if j == 0:
            r = (e[i] + a[i][0], (i,))
        else:
            outra = 1 - i
            mt, mr = f(i, j - 1)
            tt, tr = f(outra, j - 1)
            mt += a[i][j]
            tt += t[outra][j - 1] + a[i][j]
            r = (mt, mr + (i,)) if mt <= tt else (tt, tr + (i,))
        memo[(i, j)] = r
        return r

    fins = [f(i, n - 1) for i in (0, 1)]
    return min(((fins[i][0] + x[i], fins[i][1]) for i in (0, 1)), key=lambda c: c[0])


# ------------------------------------------------------------------ 3. tabela (de baixo para cima)
def resolver_tabela(inst):
    """FASTEST-WAY: preenche f[i][j] coluna a coluna; l[i][j] = linha usada na estacao j-1."""
    e, a, t, x, n = inst['e'], inst['a'], inst['t'], inst['x'], inst['n']
    f = [[0] * n for _ in range(2)]
    l = [[0] * n for _ in range(2)]
    f[0][0], f[1][0] = e[0] + a[0][0], e[1] + a[1][0]
    for j in range(1, n):
        for i in (0, 1):
            outra = 1 - i
            mesma = f[i][j - 1] + a[i][j]
            troca = f[outra][j - 1] + t[outra][j - 1] + a[i][j]
            f[i][j], l[i][j] = (mesma, i) if mesma <= troca else (troca, outra)
    fim = 0 if f[0][n - 1] + x[0] <= f[1][n - 1] + x[1] else 1
    total = f[fim][n - 1] + x[fim]
    rota = [fim]
    for j in range(n - 1, 0, -1):                     # PRINT-STATIONS: volta pela tabela l
        rota.append(l[rota[-1]][j])
    return total, tuple(reversed(rota)), f


def forca_bruta(inst):
    n = inst['n']
    return min(custo_da_rota(inst, r) for r in itertools.product((0, 1), repeat=n))


# ------------------------------------------------------------------ apresentacao
def imprimir_instancia(inst, linhas):
    n = inst['n']
    print('estacao j  ' + ''.join(f'{j:>4}' for j in range(1, n + 1)))
    for i in range(linhas):
        print(f'a[{i + 1}][j]    ' + ''.join(f'{v:>4}' for v in inst['a'][i])
              + f'    e[{i + 1}] = {inst["e"][i]:>2}   x[{i + 1}] = {inst["x"][i]:>2}')
    for i in range(linhas):
        if isinstance(inst['t'][i][0], list):          # 3 linhas: t[i][k][j], um por destino
            for k in range(linhas):
                if k != i:
                    print(f't[{i + 1}->{k + 1}][j]  ' + ''.join(f'{v:>4}' for v in inst['t'][i][k]))
        else:
            print(f't[{i + 1}][j]    ' + ''.join(f'{v:>4}' for v in inst['t'][i]))


def imprimir_rota(rota, linhas):
    print('estacao j  ' + ''.join(f'{j:>4}' for j in range(1, len(rota) + 1)))
    for i in range(linhas):
        print(f'linha {i + 1}    ' + ''.join(f'{cor("   ●", "1;32") if r == i else "   ·"}' for r in rota))
    trocas = sum(1 for j in range(1, len(rota)) if rota[j] != rota[j - 1])
    print(f'S(i,j) escolhidas: ' + ' '.join(f'S({r + 1},{j + 1})' for j, r in enumerate(rota[:7]))
          + f' ... ({trocas} transferencias)')


def medir(resolver, inst):
    global chamadas
    chamadas = 0
    t0 = time.perf_counter()
    resultado = resolver(inst)
    return resultado, chamadas, time.perf_counter() - t0


def main():
    semente = int(sys.argv[sys.argv.index('--semente') + 1]) if '--semente' in sys.argv else SEMENTE
    rng = random.Random(semente)
    inst = gerar_instancia(N, 2, rng)

    print(cor(f'LINHA DE MONTAGEM | 2 linhas x {N} estacoes | custos aleatorios (semente {semente})', '1;36'))
    imprimir_instancia(inst, 2)

    (tr, rr), cr, sr = medir(resolver_recursiva, inst)
    (tm, rm), cm, sm = medir(resolver_memoizada, inst)
    (tt, rt, _), _, st = medir(resolver_tabela, inst)
    assert tr == tm == tt == custo_da_rota(inst, rr) == custo_da_rota(inst, rm) == custo_da_rota(inst, rt)

    print(cor(f'\nTempo minimo de montagem f* = {tr}', '1;32'))
    imprimir_rota(rr, 2)

    print(cor('\nMesma recorrencia, tres implementacoes', '1;36'))
    print(f'{"implementacao":<14} {"f*":>5} {"chamadas de f":>15} {"tempo":>12}')
    print(f'{"recursiva":<14} {tr:>5} {cr:>15,} {sr * 1000:>9.1f} ms'.replace(',', '.'))
    print(f'{"memoizada":<14} {tm:>5} {cm:>15,} {sm * 1000:>9.3f} ms'.replace(',', '.'))
    print(f'{"tabela (PD)":<14} {tt:>5} {"(2n celulas)":>15} {st * 1000:>9.3f} ms')

    # crescimento com n: a recursiva dobra a cada estacao, a memoizada cresce linearmente
    crescimento = []
    for n in range(1, N + 1):
        sub = {'n': n, 'e': inst['e'], 'x': inst['x'], 'a': [l[:n] for l in inst['a']],
               't': [l[:n - 1] for l in inst['t']]}
        (v1, _), c1, s1 = medir(resolver_recursiva, sub)
        (v2, _), c2, s2 = medir(resolver_memoizada, sub)
        crescimento.append({'n': n, 'recursiva_chamadas': c1, 'recursiva_s': s1,
                            'memoizada_chamadas': c2, 'memoizada_s': s2, 'f': v1})
        assert v1 == v2
    print(f'chamadas da recursiva: 2^(n+1) - 2 = {2 ** (N + 1) - 2:,}; da memoizada: 4n - 2 = {4 * N - 2}'.replace(',', '.'))

    # forca bruta: todas as 2^n rotas, em 200 instancias pequenas
    for k in range(200):
        pequena = gerar_instancia(rng.randint(1, 10), 2, rng)
        assert resolver_recursiva(pequena)[0] == resolver_tabela(pequena)[0] == forca_bruta(pequena)
    print(cor('Conferido: recursiva = memoizada = tabela = soma direta da rota; e = forca bruta em 200 instancias (n <= 10) [OK]', '32'))

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex11_linha_montagem.json'), 'w', encoding='utf-8') as f:
        json.dump({'semente': semente, 'instancia': inst, 'f_estrela': tr, 'rota': [r + 1 for r in rr],
                   'chamadas': {'recursiva': cr, 'memoizada': cm},
                   'tempo_s': {'recursiva': sr, 'memoizada': sm, 'tabela': st},
                   'crescimento': crescimento, 'python': sys.version.split()[0]}, f, indent=1)
    print(cor('Resultados gravados em resultados/ex11_linha_montagem.json', '33'))


if __name__ == '__main__':
    main()
