#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 5 - representacao de texto com lista duplamente encadeada.

    python3 ex05_lista_dupla.py

Cada linha do texto e um no com tres campos, na ordem da figura do enunciado:

    [ prox | ant | texto ]

prox aponta para a linha seguinte e ant para a anterior; o ant da primeira linha e o prox da ultima
sao nulos (None, desenhados como a barra diagonal da figura). A lista guarda tres referencias:

    P  primeira linha (cabeca)       C  linha corrente (onde o editor esta)
    U  ultima linha (cauda; auxiliar: torna O(1) inserir no fim e percorrer de tras para a frente)

Por que lista dupla em um editor de linhas: com a referencia para um no, inserir, excluir, mover e
copiar blocos so religa ponteiros vizinhos, O(1) por linha, sem deslocar o resto do texto como numa
lista contigua (array). Achar a linha numero n custa O(min(n, N - n)): a busca parte de P ou de U,
o que estiver mais perto, e so e possivel nos dois sentidos porque cada no conhece o anterior.

Este modulo e usado pelo editor do exercicio 6 (ex06_editor.py).
"""
import os
import re
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


class No:
    """Uma linha do texto."""
    __slots__ = ('prox', 'ant', 'texto')

    def __init__(self, texto, ant=None, prox=None):
        self.prox, self.ant, self.texto = prox, ant, texto

    def __repr__(self):
        return f'No({self.texto!r})'


class ListaTexto:
    """Texto como lista duplamente encadeada de linhas, numeradas a partir de 1."""

    def __init__(self, linhas=()):
        self.P = None            # primeira linha
        self.U = None            # ultima linha
        self.C = None            # linha corrente
        self.n = 0
        self.inserir_linhas(0, linhas)          # a corrente fica na ultima linha, como na figura

    # -------------------------------------------------------------- leitura
    def __len__(self):
        return self.n

    def __iter__(self):
        """Percorre de P ate o fim, seguindo prox."""
        no = self.P
        while no:
            yield no
            no = no.prox

    def reverso(self):
        """Percorre de U ate o inicio, seguindo ant."""
        no = self.U
        while no:
            yield no
            no = no.ant

    def no(self, n):
        """No da linha n (1..N). Parte da ponta mais proxima: O(min(n, N - n))."""
        if not 1 <= n <= self.n:
            raise IndexError(f'linha {n} nao existe (o texto tem {self.n} linha(s))')
        if n <= self.n // 2 + 1:
            atual = self.P
            for _ in range(n - 1):
                atual = atual.prox
        else:
            atual = self.U
            for _ in range(self.n - n):
                atual = atual.ant
        return atual

    def posicao(self, alvo):
        """Numero da linha de um no (0 se for None)."""
        for k, no in enumerate(self, 1):
            if no is alvo:
                return k
        return 0

    def linhas(self, i=1, f=None):
        """Textos das linhas i..f (inclusive)."""
        f = self.n if f is None else f
        self._checar_intervalo(i, f)
        no, saida = self.no(i), []
        for _ in range(f - i + 1):
            saida.append(no.texto)
            no = no.prox
        return saida

    # -------------------------------------------------------------- escrita
    def _ligar_apos(self, ref, novo):
        """Liga o no novo logo depois de ref (ref None: no inicio). Quatro ponteiros, O(1)."""
        if ref is None:
            novo.ant, novo.prox = None, self.P
            if self.P:
                self.P.ant = novo
            self.P = novo
        else:
            novo.ant, novo.prox = ref, ref.prox
            if ref.prox:
                ref.prox.ant = novo
            ref.prox = novo
        if novo.prox is None:
            self.U = novo
        self.n += 1

    def _desligar(self, no):
        """Tira o no da lista religando os vizinhos entre si. O(1)."""
        if no.ant:
            no.ant.prox = no.prox
        else:
            self.P = no.prox
        if no.prox:
            no.prox.ant = no.ant
        else:
            self.U = no.ant
        no.ant = no.prox = None
        self.n -= 1

    def inserir_linhas(self, n, textos):
        """Insere os textos depois da linha n (0 = antes da primeira). Devolve o ultimo no inserido,
        que vira a linha corrente."""
        if not 0 <= n <= self.n:
            raise IndexError(f'linha {n} nao existe (use 0 a {self.n})')
        ref = self.no(n) if n else None
        for texto in textos:
            novo = No(texto)
            self._ligar_apos(ref, novo)
            ref = novo
        if textos:
            self.C = ref
        return ref if textos else None

    def excluir(self, i, f):
        """Exclui as linhas i..f. A corrente passa a ser a linha seguinte ao bloco (ou a anterior,
        se o bloco ia ate o fim)."""
        self._checar_intervalo(i, f)
        no = self.no(i)
        antes = no.ant
        for _ in range(f - i + 1):
            seguinte = no.prox
            self._desligar(no)
            no = seguinte
        self.C = no if no else antes
        return f - i + 1

    def duplicar(self, i, f, p):
        """Copia as linhas i..f para depois da linha p. Le o bloco antes de inserir: funciona mesmo
        com p dentro do proprio bloco."""
        return self.inserir_linhas(p, self.linhas(i, f))

    def mover(self, i, f, p):
        """Move o bloco i..f para depois da linha p (p fora do bloco). So religa ponteiros: o bloco
        sai inteiro com dois religamentos e entra com outros dois, qualquer que seja o tamanho."""
        self._checar_intervalo(i, f)
        if i <= p <= f:
            raise ValueError('o destino nao pode estar dentro do bloco movido')
        a, b = self.no(i), self.no(f)
        destino = self.no(p) if p else None
        tamanho = f - i + 1
        # desliga o bloco a..b inteiro
        if a.ant: a.ant.prox = b.prox
        else: self.P = b.prox
        if b.prox: b.prox.ant = a.ant
        else: self.U = a.ant
        # religa depois do destino
        seguinte = destino.prox if destino else self.P
        a.ant, b.prox = destino, seguinte
        if destino: destino.prox = a
        else: self.P = a
        if seguinte: seguinte.ant = b
        else: self.U = b
        self.C = b
        return tamanho

    def alterar(self, n, texto):
        no = self.no(n)
        no.texto = texto
        self.C = no

    def _checar_intervalo(self, i, f):
        if not (1 <= i <= f <= self.n):
            raise IndexError(f'intervalo {i},{f} invalido (o texto tem {self.n} linha(s))')

    def verificar(self):
        """Confere os invariantes: ida e volta pelos ponteiros dao as mesmas linhas, ant e prox
        sao simetricos, P.ant e U.prox sao nulos e a contagem bate."""
        ida = list(self)
        volta = list(self.reverso())
        assert ida == volta[::-1] and len(ida) == self.n
        assert (self.P is None) == (self.U is None) == (self.n == 0)
        if self.P:
            assert self.P.ant is None and self.U.prox is None
        for no in ida:
            assert no.prox is None or no.prox.ant is no
        return True

    # -------------------------------------------------------------- representacao
    def desenhar(self):
        """Desenho da lista no formato da figura do enunciado: [prox | ant | texto], ponteiros
        prox descendo (▼) e ant subindo (▲); ╲ e um ponteiro nulo."""
        if not self.P:
            return '  P ──► ╲   (lista vazia)'
        largura = max(len(no.texto) for no in self) + 2
        X0 = 9                                                # coluna da borda esquerda da caixa
        def borda(esq, prox, meio, ant, dir_):
            return ' ' * X0 + esq + '──' + prox + '──' + meio + '──' + ant + '──' + meio + '─' * largura + dir_
        saida = [' ' * X0 + ' prox   ant']
        nos = list(self)
        for k, no in enumerate(nos):
            topo_ant = '┴' if no.ant else '─'
            saida.append(borda('┌', '─', '┬', topo_ant, '┐'))
            rotulo = []
            if no is self.P: rotulo.append('P')
            if no is self.C: rotulo.append('C')
            seta = (','.join(rotulo) + ' ──► ').rjust(X0) if rotulo else ' ' * X0
            p = '●' if no.prox else '╲'
            a = '●' if no.ant else '╲'
            nota = []
            if no is self.P: nota.append('P aponta para a primeira linha')
            if no is self.C: nota.append('C aponta para a linha corrente')
            saida.append(f'{seta}│  {p}  │  {a}  │ {no.texto.ljust(largura - 1)}│ {k + 1}'
                         + (cor('   ← ' + ' · '.join(nota), '33') if nota else ''))
            saida.append(borda('└', '┼' if no.prox else '─', '┴', '▲' if no.prox else '─', '┘'))
            if no.prox:
                saida.append(' ' * X0 + '   ▼     │')
        return '\n'.join(saida)

    def listar(self, i=1, f=None):
        f = self.n if f is None else f
        if not self.n:
            return '  (texto vazio)'
        saida, no = [], self.no(i)
        for k in range(i, f + 1):
            marca = cor('>', '33') if no is self.C else ' '
            saida.append(f'{marca}{k:>4}  {no.texto}')
            no = no.prox
        return '\n'.join(saida)


ROUSSEAU = ['"A natureza,', 'dizem-nos,', 'é apenas o hábito..."', '(Rousseau)']


def titulo(texto):
    print('\n' + cor(texto, '1;36'))


def main():
    texto = ListaTexto(ROUSSEAU)
    titulo('1) O texto de Rousseau como lista duplamente encadeada (P na primeira, C na corrente)')
    print(texto.desenhar())

    titulo('2) Percurso nos dois sentidos')
    print('  P -> prox -> ... :', ' | '.join(no.texto for no in texto))
    print('  U -> ant  -> ... :', ' | '.join(no.texto for no in texto.reverso()))

    titulo('3) Operacoes de um editor de linhas (so religam ponteiros vizinhos)')
    def mostrar(rotulo):
        texto.verificar()
        linhas = ' | '.join(no.texto for no in texto)
        print(f'  {rotulo:<34} {linhas}   {cor(f"(C = {texto.posicao(texto.C)})", "33")}')
    texto.inserir_linhas(2, ['(inserida)'])
    mostrar('inserir depois da linha 2')
    texto.mover(3, 3, 0)
    mostrar('mover a linha 3 para o inicio')
    texto.excluir(1, 1)
    mostrar('excluir a linha 1')
    texto.duplicar(1, 2, 4)
    mostrar('copiar as linhas 1-2 depois da 4')
    texto.excluir(5, 6)
    mostrar('excluir as linhas 5-6')
    print(cor('  invariantes conferidos (ida = volta, ant/prox simetricos, P.ant = U.prox = None): [OK]', '32'))

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex05_representacao.txt'), 'w', encoding='utf-8') as f:
        f.write(re.sub(r'\x1b\[[0-9;]*m', '', ListaTexto(ROUSSEAU).desenhar()) + '\n')


if __name__ == '__main__':
    main()
