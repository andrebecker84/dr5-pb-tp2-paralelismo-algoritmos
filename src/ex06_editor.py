#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 6 - editor de linhas sobre a lista duplamente encadeada do exercicio 5.

    python3 ex06_editor.py [arquivo]            interativo (o arquivo opcional e carregado no inicio)
    python3 ex06_editor.py < roteiro.txt         le os comandos de um arquivo e ecoa cada um

Comandos (linhas numeradas a partir de 1; parametros separados por virgula):

    I <n>            insere as linhas digitadas depois da linha n (sem n: depois da corrente;
                     I 0 insere no inicio). Uma linha com apenas "." encerra a insercao.
    E <i>,<f>        exclui as linhas i a f (sem parametros: so a corrente; E i: so a linha i)
    D <i>,<f>,<p>    duplica o bloco i..f logo depois da linha p
    L <i>,<f>        lista as linhas i a f (sem parametros: o texto todo; L i: so a linha i)
    C <arq>,<n>      carrega o arquivo depois da linha n (sem n: depois da corrente)
    S <arq>,<i>,<f>  salva as linhas i a f no arquivo (sem i e f: o texto todo)
    A <n>            altera o texto da linha n (sem n: a corrente)
    F                finaliza
    H                mostra esta ajuda

A linha corrente (C da figura do exercicio 5) e marcada com ">" na listagem e acompanha a ultima
operacao: a ultima linha inserida, carregada ou duplicada, a linha alterada, ou a seguinte ao bloco
excluido.
"""
import os
import sys

from ex05_lista_dupla import ListaTexto, cor

INTERATIVO = sys.stdin.isatty()

AJUDA = """\
  I <n>            insere depois da linha n (sem n: depois da corrente). "." sozinho encerra
  E <i>,<f>        exclui as linhas i..f (sem parametros: a corrente)
  D <i>,<f>,<p>    duplica o bloco i..f depois da linha p
  L <i>,<f>        lista i..f (sem parametros: tudo)
  C <arq>,<n>      carrega o arquivo depois da linha n (sem n: depois da corrente)
  S <arq>,<i>,<f>  salva i..f no arquivo (sem i,f: tudo)
  A <n>            altera a linha n
  F                finaliza"""


class ErroComando(Exception):
    pass


def ler(prompt):
    """input() que ecoa o que foi lido quando os comandos vem de um arquivo (roteiro)."""
    linha = input(prompt)
    if not INTERATIVO:
        print(linha)
    return linha


def inteiros(params, minimo, maximo, nome):
    if not minimo <= len(params) <= maximo:
        raise ErroComando(f'{nome}: esperava de {minimo} a {maximo} parametro(s), recebeu {len(params)}')
    try:
        return [int(p) for p in params]
    except ValueError:
        raise ErroComando(f'{nome}: os parametros devem ser numeros de linha') from None


class Editor:
    def __init__(self, texto=None):
        self.texto = texto or ListaTexto()

    @property
    def corrente(self):
        return self.texto.posicao(self.texto.C)

    # ---------------------------------------------------------- comandos
    def inserir(self, params):
        (n,) = inteiros(params, 0, 1, 'I') or [self.corrente]
        if not 0 <= n <= len(self.texto):
            raise ErroComando(f'I: a linha {n} nao existe (use 0 a {len(self.texto)})')
        print(cor(f'  modo de insercao depois da linha {n}. Um "." sozinho encerra', '2'))
        novas = []
        while True:
            try:
                linha = ler(f'{n + len(novas) + 1:>5}: ')
            except EOFError:
                break
            if linha == '.':
                break
            novas.append(linha)
        self.texto.inserir_linhas(n, novas)
        return f'{len(novas)} linha(s) inserida(s)'

    def excluir(self, params):
        nums = inteiros(params, 0, 2, 'E')
        if not nums:
            if not self.texto.C:
                raise ErroComando('E: o texto esta vazio')
            nums = [self.corrente]
        i, f = (nums * 2)[:2]
        return f'{self.texto.excluir(i, f)} linha(s) excluida(s)'

    def duplicar(self, params):
        i, f, p = inteiros(params, 3, 3, 'D')
        self.texto.duplicar(i, f, p)
        return f'bloco {i}-{f} duplicado depois da linha {p}'

    def listar(self, params):
        nums = inteiros(params, 0, 2, 'L')
        if not nums:
            print(self.texto.listar())
            return None
        i, f = (nums * 2)[:2]
        self.texto._checar_intervalo(i, f)
        print(self.texto.listar(i, f))
        return None

    def carregar(self, params):
        if not params or not params[0]:
            raise ErroComando('C: informe o arquivo')
        arquivo = params[0]
        (n,) = inteiros(params[1:], 0, 1, 'C') or [self.corrente]
        try:
            with open(arquivo, encoding='utf-8') as f:
                linhas = f.read().splitlines()
        except OSError as e:
            raise ErroComando(f'C: nao foi possivel ler {arquivo}: {e.strerror}') from None
        self.texto.inserir_linhas(n, linhas)
        return f'{len(linhas)} linha(s) de {arquivo} carregada(s) depois da linha {n}'

    def salvar(self, params):
        if not params or not params[0]:
            raise ErroComando('S: informe o arquivo')
        arquivo = params[0]
        nums = inteiros(params[1:], 0, 2, 'S')
        if len(nums) == 1:
            raise ErroComando('S: informe as duas linhas (i,f) ou nenhuma')
        i, f = nums or [1, len(self.texto)]
        linhas = self.texto.linhas(i, f) if len(self.texto) else []
        try:
            with open(arquivo, 'w', encoding='utf-8') as saida:
                saida.write('\n'.join(linhas) + ('\n' if linhas else ''))
        except OSError as e:
            raise ErroComando(f'S: nao foi possivel gravar {arquivo}: {e.strerror}') from None
        return f'{len(linhas)} linha(s) salva(s) em {arquivo}'

    def alterar(self, params):
        (n,) = inteiros(params, 0, 1, 'A') or [self.corrente]
        atual = self.texto.no(n).texto
        print(f'{n:>5}: {atual}')
        novo = ler('novo : ')
        self.texto.alterar(n, novo if novo else atual)
        return f'linha {n} alterada' if novo else f'linha {n} mantida'

    COMANDOS = {'I': inserir, 'E': excluir, 'D': duplicar, 'L': listar,
                'C': carregar, 'S': salvar, 'A': alterar}

    def executar(self, linha):
        """Interpreta uma linha de comando. Devolve False quando o comando e F."""
        linha = linha.strip()
        if not linha:
            return True
        letra, resto = linha[0].upper(), linha[1:].strip()
        if letra == 'F':
            return False
        if letra == 'H':
            print(AJUDA)
            return True
        if letra not in self.COMANDOS:
            raise ErroComando(f'comando "{letra}" desconhecido (H mostra a ajuda)')
        params = [p.strip() for p in resto.split(',')] if resto else []
        try:
            mensagem = self.COMANDOS[letra](self, params)
        except (IndexError, ValueError) as e:
            raise ErroComando(f'{letra}: {e}') from None
        if mensagem:
            print(cor('  ' + mensagem, '32'))
        return True

    def prompt(self):
        return cor(f'[{len(self.texto)} linhas, corrente {self.corrente}]', '36') + ' > '


def main():
    editor = Editor()
    print(cor('Editor de linhas | lista duplamente encadeada | comandos: I E D L C S A F (H: ajuda)', '1;36'))
    if len(sys.argv) > 1:
        editor.executar(f'C {sys.argv[1]},0')
    while True:
        try:
            linha = ler(editor.prompt())
        except EOFError:
            break
        try:
            if not editor.executar(linha):
                break
        except ErroComando as e:
            print(cor('  erro: ' + str(e), '31'))
    editor.texto.verificar()
    print(cor('Fim da edicao.', '1;36'))


if __name__ == '__main__':
    main()
