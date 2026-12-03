#!/usr/bin/env bash
# Executa os 12 exercicios em sequencia, dentro do container, e grava resultados/.
# O editor do exercicio 6 le os comandos de ex06_roteiro.txt.
#
#     docker run --rm -v "$PWD":/tp2 pb-tp2 ./executar_todos.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p resultados
make -s

passo() { printf '\n\033[1;35m=== %s ===\033[0m\n' "$1"; }

passo 'Exercicio 1 - pi com OpenMP';            ./ex01_executar.sh
passo 'Exercicio 2 - downloads com asyncio';    python3 ex02_downloads.py
passo 'Exercicio 3 - QuickSort';                python3 ex03_quicksort.py
passo 'Exercicio 4 - QuickSelect';              python3 ex04_quickselect.py
passo 'Exercicio 5 - lista duplamente encadeada'; python3 ex05_lista_dupla.py
passo 'Exercicio 6 - editor de linhas';         python3 ex06_editor.py < ex06_roteiro.txt
passo 'Exercicio 7 - tamanho das pastas';       python3 ex07_tamanho_pastas.py
passo 'Exercicio 8 - regua';                    python3 ex08_regua.py 4
passo 'Exercicio 9 - brilho com OpenMP';        ./ex09_brilho resultados/ex09_brilho.csv
passo 'Exercicio 10 - produtor e consumidor';   python3 ex10_produtor_consumidor.py
passo 'Exercicio 11 - linha de montagem (2)';   python3 ex11_linha_montagem.py
passo 'Exercicio 12 - linha de montagem (3)';   python3 ex12_linha_montagem_3.py
passo 'Desempenho dos exercicios 5 a 8';        python3 desempenho_5a8.py
