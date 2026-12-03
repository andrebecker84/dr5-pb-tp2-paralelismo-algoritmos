#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 7 - tamanho total de uma pasta com subpastas aninhadas, por recursao.

    python3 ex07_tamanho_pastas.py

O sistema de arquivos e um dicionario: cada chave e um nome; se o valor for um dicionario, e uma
PASTA (que pode conter outras pastas, sem limite de profundidade); se for um numero, e um ARQUIVO
com aquele tamanho.

tamanho_total(pasta) segue a definicao recursiva do problema:
    caso base     : um arquivo (numero) tem o proprio tamanho;
    caso recursivo: uma pasta tem a soma dos tamanhos de tudo o que contem.
Cada item e visitado exatamente uma vez: tempo O(I), I = numero de itens (arquivos + pastas), e
pilha de chamadas O(h), h = profundidade da arvore.

Alem da soma, o programa desenha a arvore com o total de cada pasta, confere o resultado contra
uma versao iterativa (pilha explicita, sem recursao) e mostra o limite de profundidade da recursao
do Python com uma arvore gerada de 5.000 niveis.
"""
import json
import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


sistema_arquivos = {
    "Documentos": {
        "Trabalho": {"projeto1.pdf": 500, "projeto2.pdf": 300},
        "Pessoal": {"receitas.txt": 10},
    },
    "Imagens": {
        "Ferias": {"foto1.jpg": 2000, "foto2.jpg": 3000},
        "logo.png": 150
    },
    "README.txt": 5
}


def tamanho_total(item):
    """Soma o tamanho de todos os arquivos dentro de item (pasta ou arquivo)."""
    if not isinstance(item, dict):           # caso base: arquivo, devolve o proprio tamanho
        return item
    total = 0
    for conteudo in item.values():           # caso recursivo: soma o tamanho de cada filho,
        total += tamanho_total(conteudo)     # seja ele arquivo ou outra pasta
    return total


def tamanho_iterativo(item):
    """Mesma soma com uma pilha explicita: confere a versao recursiva e nao tem limite de profundidade."""
    total, pilha = 0, [item]
    while pilha:
        atual = pilha.pop()
        if isinstance(atual, dict):
            pilha.extend(atual.values())
        else:
            total += atual
    return total


def desenhar(pasta, prefixo=''):
    """Arvore no estilo do comando tree, com o tamanho de cada item (recursiva tambem)."""
    linhas = []
    itens = list(pasta.items())
    for k, (nome, conteudo) in enumerate(itens):
        ultimo = k == len(itens) - 1
        ramo = '└── ' if ultimo else '├── '
        if isinstance(conteudo, dict):
            linhas.append(f'{prefixo}{ramo}{cor(nome + "/", "1;34")}  {cor(str(tamanho_total(conteudo)), "33")}')
            linhas += desenhar(conteudo, prefixo + ('    ' if ultimo else '│   '))
        else:
            linhas.append(f'{prefixo}{ramo}{nome}  {conteudo}')
    return linhas


def estatisticas(item, nivel=0):
    """(arquivos, pastas, profundidade maxima) por recursao."""
    if not isinstance(item, dict):
        return 1, 0, nivel
    arquivos, pastas, prof = 0, 1, nivel
    for conteudo in item.values():
        a, p, h = estatisticas(conteudo, nivel + 1)
        arquivos, pastas, prof = arquivos + a, pastas + p, max(prof, h)
    return arquivos, pastas, prof


def corrente_profunda(niveis):
    """Pasta com `niveis` subpastas encadeadas e um arquivo de 1 unidade no fundo."""
    fundo = {'arquivo.bin': 1}
    for k in range(niveis):
        fundo = {f'nivel{niveis - k}': fundo}
    return fundo


def main():
    total = tamanho_total(sistema_arquivos)
    arquivos, pastas, prof = estatisticas(sistema_arquivos)

    print(cor('Sistema de arquivos (tamanho de cada pasta calculado por recursao)', '1;36'))
    print(cor('/', '1;34') + '  ' + cor(str(total), '33'))
    print('\n'.join(desenhar(sistema_arquivos)))
    print()
    print(f'tamanho_total(sistema_arquivos) = {cor(str(total), "1;32")}')
    print(f'conferencia iterativa (pilha)   = {tamanho_iterativo(sistema_arquivos)}')
    print(f'{arquivos} arquivos em {pastas - 1} pastas (fora a raiz), profundidade {prof}')
    print('Por pasta: ' + ' | '.join(f'{n} = {tamanho_total(c)}' for n, c in sistema_arquivos.items()))

    print(cor('\nLimite da recursao', '1;36'))
    limite = sys.getrecursionlimit()
    funda = corrente_profunda(5000)
    print(f'sys.getrecursionlimit() = {limite}. Arvore com 5.000 niveis de pastas:')
    try:
        tamanho_total(funda)
        print('  recursiva : concluiu')
    except RecursionError:
        print('  recursiva : RecursionError (cada nivel ocupa um quadro da pilha de chamadas)')
    print(f'  iterativa : {tamanho_iterativo(funda)} (pilha explicita no heap, sem esse limite)')

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex07_tamanho_pastas.json'), 'w', encoding='utf-8') as f:
        json.dump({'total': total, 'arquivos': arquivos, 'pastas': pastas - 1, 'profundidade': prof,
                   'por_pasta': {n: tamanho_total(c) for n, c in sistema_arquivos.items()},
                   'limite_recursao': limite}, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
