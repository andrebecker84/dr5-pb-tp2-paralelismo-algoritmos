#!/usr/bin/env bash
# Exercicio 1 - executa ex01_pi com 1, 2, 4, 6, 8 ... threads (ate o numero de processadores),
# REPETICOES vezes cada, e grava as medicoes em resultados/ex01_pi.csv. No fim roda a comparacao
# reduction x sem reduction x atomic e grava em resultados/ex01_corrida.csv.
#
#     ./ex01_executar.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p resultados
make -s ex01_pi

REPETICOES=5
MAX=$(nproc)
THREADS="1 2"
for ((k = 4; k <= MAX; k += 2)); do THREADS="$THREADS $k"; done
[[ " $THREADS " == *" $MAX "* ]] || THREADS="$THREADS $MAX"

echo "threads,repeticao,pi,erro,tempo_s" > resultados/ex01_pi.csv
printf '%8s %18s %11s %10s %9s\n' threads pi erro "tempo*" speedup
for T in $THREADS; do
    tempos=()
    for ((r = 1; r <= REPETICOES; r++)); do
        linha=$(OMP_NUM_THREADS=$T ./ex01_pi --csv)
        echo "${linha%%,*},$r,${linha#*,}" >> resultados/ex01_pi.csv
        tempos+=("${linha##*,}")
    done
    # mediana dos tempos da rodada e speedup em relacao a 1 thread
    med=$(printf '%s\n' "${tempos[@]}" | sort -g | awk '{v[NR]=$1} END {print v[int((NR+1)/2)]}')
    [[ $T == 1 ]] && T1=$med
    IFS=, read -r _ pi erro _ <<< "$linha"
    printf '%8d %18s %11s %8.4f s %8.2fx\n' "$T" "$pi" "$erro" "$med" "$(awk "BEGIN {print $T1 / $med}")"
done
echo "* mediana de $REPETICOES execucoes"

echo
echo "Comparacao com $(nproc) threads: reduction x sem reduction x atomic"
OMP_NUM_THREADS=$MAX ./ex01_pi --corrida | tee resultados/ex01_corrida.csv \
    | awk -F, '{printf "%-18s %8s %18s %11s %10s\n", $1, $2, $3, $4, $5}'
