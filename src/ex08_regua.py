#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 8 - regua de ordem n no intervalo [0 .. 2^n], por recursao.

    python3 ex08_regua.py [n]          (padrao: n = 4, a regua da figura do enunciado)

A regua tem 2^n + 1 marcas, nas posicoes 0, 1, ..., 2^n. As pontas (0 e 2^n) nao tem traco. O
ponto medio do intervalo recebe o traco mais longo, de comprimento n; os pontos medios das duas
metades recebem n - 1; e assim por diante, ate os tracos de comprimento 1 (SEDGEWICK; WAYNE, 2011).

regua(inicio, fim, n) imprime as marcas ESTRITAMENTE dentro de (inicio, fim):
    caso base     : n = 0, o intervalo nao tem marcas internas;
    caso recursivo: meio = (inicio + fim) // 2
                    regua(inicio, meio, n - 1)       metade de cima
                    marca(meio, n)                   traco de comprimento n no meio
                    regua(meio, fim, n - 1)          metade de baixo
E um percurso em ordem (in-order) de uma arvore binaria completa de altura n: a impressao sai na
ordem das posicoes, de 0 a 2^n.

Custo: T(n) = 2 T(n - 1) + 1 = 2^n - 1 marcas internas, O(2^n), linear no tamanho da saida.
A pilha de chamadas tem profundidade n.
"""
import sys

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


saida = []                                   # (posicao, comprimento), para conferir as contagens


def marca(posicao, comprimento):
    saida.append((posicao, comprimento))
    print(f'{posicao:>4} {cor("•", "2")} {"-" * comprimento}')


def regua(inicio, fim, n):
    """Imprime as marcas internas de (inicio, fim), com o traco do meio de comprimento n."""
    if n == 0:                               # caso base: intervalo unitario, nada a marcar
        return
    meio = (inicio + fim) // 2
    regua(inicio, meio, n - 1)
    marca(meio, n)
    regua(meio, fim, n - 1)


def imprimir_regua(n):
    """Regua completa de ordem n: as duas pontas (sem traco) e as marcas internas."""
    saida.clear()
    marca(0, 0)
    regua(0, 2 ** n, n)
    marca(2 ** n, 0)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    print(cor(f'Regua de ordem {n} no intervalo [0 .. {2 ** n}]', '1;36'))
    imprimir_regua(n)
    # conferencias: 2^n + 1 marcas; o traco de comprimento k aparece 2^(n-k) vezes
    print()
    print(f'marcas: {len(saida)} (2^{n} + 1 = {2 ** n + 1})')
    contagem = {k: sum(1 for _, c in saida if c == k) for k in range(1, n + 1)}
    print('tracos por comprimento: ' + ', '.join(f'{k} -> {v}' for k, v in contagem.items())
          + f'  (esperado 2^(n-k): ' + ', '.join(str(2 ** (n - k)) for k in contagem) + ')')
    assert len(saida) == 2 ** n + 1
    assert all(v == 2 ** (n - k) for k, v in contagem.items())
    assert [p for p, _ in saida] == list(range(2 ** n + 1))
    print(cor('[OK] posicoes em ordem e contagens conferidas', '32'))


if __name__ == '__main__':
    main()
