#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analise de desempenho dos exercicios 5 a 8: mede as funcoes dos proprios programas.

    python3 desempenho_5a8.py

  5. lista dupla : inserir e excluir no meio com a referencia do no, contra a list do Python
                   (que desloca os elementos), e o custo de achar a linha do meio.
  6. editor      : o par de comandos D + E no inicio e no meio do texto, e o L do texto todo.
  7. pastas      : soma recursiva e iterativa em arvores cada vez maiores.
  8. regua       : regua(0, 2^n, n) para n = 4 a 18, com a impressao descartada.

Cada valor e a mediana de REPETICOES medidas. Grava resultados/desempenho_5a8.json.
"""
import contextlib
import gc
import json
import os
import statistics
import time

from ex05_lista_dupla import ListaTexto, No, cor
from ex06_editor import Editor
from ex07_tamanho_pastas import tamanho_iterativo, tamanho_total
import ex08_regua

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')
REPETICOES = 7


def medir(funcao, vezes=1):
    """Mediana, em microssegundos por chamada, de REPETICOES lotes de `vezes` chamadas."""
    tempos = []
    for _ in range(REPETICOES):
        gc.collect()
        gc.disable()
        t0 = time.perf_counter_ns()
        for _ in range(vezes):
            funcao()
        tempos.append((time.perf_counter_ns() - t0) / vezes / 1000)
        gc.enable()
    return statistics.median(tempos)


def lista_dupla(n):
    texto = ListaTexto([f'linha {k}' for k in range(n)])
    vetor = [f'linha {k}' for k in range(n)]
    meio = n // 2
    ref = texto.no(meio)

    def na_lista():
        novo = No('nova')
        texto._ligar_apos(ref, novo)
        texto._desligar(novo)

    def no_vetor():
        vetor.insert(meio, 'nova')
        del vetor[meio]

    return {'n': n, 'lista_us': medir(na_lista, 500), 'vetor_us': medir(no_vetor, 500),
            'achar_us': medir(lambda: texto.no(meio), 3)}


def editor(n):
    ed = Editor(ListaTexto([f'linha {k}' for k in range(n)]))
    meio = n // 2

    def par(linha):
        ed.executar(f'D {linha},{linha},{linha}')
        ed.executar(f'E {linha + 1}')

    return {'n': n, 'inicio_us': medir(lambda: par(1), 50), 'meio_us': medir(lambda: par(meio), 3),
            'listar_us': medir(lambda: ed.executar('L'))}


def pastas(k):
    """k pastas, cada uma com 10 subpastas de 10 arquivos: 111 k itens."""
    arvore = {f'p{a}': {f's{b}': {f'f{c}': 1 for c in range(10)} for b in range(10)} for a in range(k)}
    assert tamanho_total(arvore) == tamanho_iterativo(arvore) == 100 * k
    return {'n': 111 * k, 'recursiva_us': medir(lambda: tamanho_total(arvore)),
            'iterativa_us': medir(lambda: tamanho_iterativo(arvore))}


def regua(n):
    def desenhar():
        ex08_regua.saida.clear()
        ex08_regua.regua(0, 2 ** n, n)
    return {'n': n, 'marcas': 2 ** n - 1, 'tempo_us': medir(desenhar)}


def mostrar(titulo, linhas, colunas):
    print(cor(titulo, '1;36'))
    print(''.join(f'{rotulo:>16}' for _, rotulo in colunas))
    for l in linhas:
        print(''.join(f'{l[c]:>16}' if isinstance(l[c], int) else f'{l[c]:>13.2f} us' for c, _ in colunas))


def main():
    with open(os.devnull, 'w') as nada, contextlib.redirect_stdout(nada):
        r = {'ex05': [lista_dupla(1000 * 2 ** k) for k in range(0, 10)],
             'ex06': [editor(1000 * 2 ** k) for k in range(0, 7)],
             'ex07': [pastas(10 * 2 ** k) for k in range(0, 9)],
             'ex08': [regua(n) for n in range(4, 19)]}

    mostrar('Exercicio 5 | inserir + excluir no meio do texto', r['ex05'][::3],
            [('n', 'linhas'), ('lista_us', 'lista dupla'), ('vetor_us', 'list (vetor)'), ('achar_us', 'achar o meio')])
    mostrar('Exercicio 6 | comandos do editor', r['ex06'][::2],
            [('n', 'linhas'), ('inicio_us', 'D+E no inicio'), ('meio_us', 'D+E no meio'), ('listar_us', 'L (tudo)')])
    mostrar('Exercicio 7 | soma dos tamanhos', r['ex07'][::2],
            [('n', 'itens'), ('recursiva_us', 'recursiva'), ('iterativa_us', 'iterativa')])
    mostrar('Exercicio 8 | regua de ordem n', r['ex08'][::4] + r['ex08'][-1:],
            [('n', 'n'), ('marcas', 'marcas'), ('tempo_us', 'tempo')])

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'desempenho_5a8.json'), 'w', encoding='utf-8') as f:
        json.dump({'repeticoes': REPETICOES, **r}, f, indent=2)
    print(cor('Resultados gravados em resultados/desempenho_5a8.json', '33'))


if __name__ == '__main__':
    main()
