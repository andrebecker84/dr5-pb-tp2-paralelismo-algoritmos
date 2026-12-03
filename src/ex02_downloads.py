#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 2 - motor de um gerenciador de downloads com asyncio.

    python3 ex02_downloads.py [--semente N]

a. baixar_arquivo(nome_arquivo) e uma corrotina (async def).
b. O "download" e simulado por asyncio.sleep(t), t aleatorio entre 1 e 5 s: enquanto uma corrotina
   espera a rede, o laco de eventos executa as outras. Nada bloqueia a thread principal.
c. Cada download imprime quando comeca e quando termina, com o instante relativo ao inicio.
d. main() dispara todos os downloads ao mesmo tempo com asyncio.gather.
e. No fim, o relatorio mostra o tempo total e a lista de arquivos baixados.
f. "virus.exe" lanca ArquivoBloqueado. Com return_exceptions=True, o gather devolve a excecao no
   lugar do resultado desse arquivo, em vez de cancelar os outros: todos os demais terminam.

O tempo total fica perto do download mais longo (max), e nao da soma dos tempos (sum), que e o que
um laco sincrono gastaria. Os tempos e a linha do tempo vao para resultados/ex02_downloads.json.
"""
import asyncio
import json
import os
import random
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')

ARQUIVOS = ['relatorio_anual.pdf', 'foto_ferias.jpg', 'musica.mp3', 'virus.exe', 'video_aula.mp4',
            'dataset.csv', 'instalador.deb', 'apresentacao.pptx', 'livro.epub', 'backup.zip']
BLOQUEADOS = {'virus.exe'}

COR = sys.stdout.isatty()
def cor(texto, codigo):
    return f'\033[{codigo}m{texto}\033[0m' if COR else texto


class ArquivoBloqueado(Exception):
    """Download recusado pela verificacao de seguranca."""


inicio_programa = 0.0
linha_do_tempo = []          # (arquivo, inicio_s, fim_s, situacao), usada no grafico do notebook


def agora():
    return time.perf_counter() - inicio_programa


async def baixar_arquivo(nome_arquivo):
    """Simula o download de um arquivo. Devolve (nome, segundos) ou lanca ArquivoBloqueado."""
    duracao = random.uniform(1, 5)                     # tempo de rede simulado, entre 1 e 5 s
    t0 = agora()
    print(f'[{t0:5.2f} s] {cor("INICIO ", "36")} {nome_arquivo:<22} (previsto {duracao:.2f} s)')
    if nome_arquivo in BLOQUEADOS:
        await asyncio.sleep(duracao / 4)               # a verificacao acontece no meio da transferencia
        linha_do_tempo.append((nome_arquivo, t0, agora(), 'bloqueado'))
        print(f'[{agora():5.2f} s] {cor("ERRO   ", "31")} {nome_arquivo:<22} bloqueado pelo antivirus')
        raise ArquivoBloqueado(f'{nome_arquivo}: arquivo potencialmente malicioso')
    await asyncio.sleep(duracao)                       # cede o controle ao laco de eventos
    linha_do_tempo.append((nome_arquivo, t0, agora(), 'ok'))
    print(f'[{agora():5.2f} s] {cor("FIM    ", "32")} {nome_arquivo:<22} {duracao:.2f} s')
    return nome_arquivo, duracao


async def main(arquivos):
    global inicio_programa
    inicio_programa = time.perf_counter()
    print(cor(f'Disparando {len(arquivos)} downloads simultaneos\n', '1;36'))

    # Todas as corrotinas sao agendadas de uma vez. return_exceptions=True: uma falha vira um valor
    # na lista de resultados, na mesma posicao do arquivo, e nao interrompe os outros downloads.
    resultados = await asyncio.gather(*(baixar_arquivo(a) for a in arquivos), return_exceptions=True)

    total = agora()
    baixados = [r for r in resultados if not isinstance(r, BaseException)]
    falhas = [(a, r) for a, r in zip(arquivos, resultados) if isinstance(r, BaseException)]
    soma = sum(d for _, d in baixados)
    maior = max(d for _, d in baixados)

    print(cor('\nRELATORIO FINAL', '1;36'))
    print(f'Arquivos baixados ({len(baixados)} de {len(arquivos)}):')
    for nome, dur in baixados:
        print(f'  {cor("[OK]", "32")} {nome:<22} {dur:5.2f} s')
    for nome, erro in falhas:
        print(f'  {cor("[X] ", "31")} {nome:<22} {type(erro).__name__}: {erro}')
    print(f'\nTempo total (concorrente)     : {total:5.2f} s')
    print(f'Download mais longo           : {maior:5.2f} s')
    print(f'Soma dos tempos (se sincrono) : {soma:5.2f} s  ->  {soma / total:.1f}x mais rapido')

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex02_downloads.json'), 'w', encoding='utf-8') as f:
        json.dump({'arquivos': arquivos, 'total_s': total, 'maior_s': maior, 'soma_s': soma,
                   'baixados': [n for n, _ in baixados], 'falhas': [n for n, _ in falhas],
                   'python': sys.version.split()[0],
                   'linha_do_tempo': [dict(zip(('arquivo', 'inicio_s', 'fim_s', 'situacao'), x))
                                      for x in linha_do_tempo]}, f, ensure_ascii=False, indent=2)
    return baixados, falhas


if __name__ == '__main__':
    if '--semente' in sys.argv:
        random.seed(int(sys.argv[sys.argv.index('--semente') + 1]))
    asyncio.run(main(ARQUIVOS))
