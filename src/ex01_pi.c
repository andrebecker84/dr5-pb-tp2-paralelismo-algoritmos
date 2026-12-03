/*
 * Exercicio 1 - calculo de pi por integracao numerica com OpenMP.
 *
 *     gcc -O2 -Wall -fopenmp ex01_pi.c -o ex01_pi
 *     export OMP_NUM_THREADS=4; ./ex01_pi          relatorio da execucao
 *     ./ex01_pi --csv                               uma linha CSV (usada por ex01_executar.sh)
 *     ./ex01_pi --corrida                           reduction x sem reduction x atomic
 *
 * pi = integral de 0 a 1 de 4 / (1 + x^2) dx. A area e aproximada pela soma de NUM_PASSOS
 * retangulos de largura passo = 1 / NUM_PASSOS, cada um com a altura de f no ponto medio
 * (regra do ponto medio): pi ~ passo * soma f((i + 0,5) * passo), i = 0 .. NUM_PASSOS - 1.
 *
 * Os tres conceitos do exercicio:
 *   divisao de carga  : "parallel for" reparte as iteracoes do laco entre as threads. Sem a
 *                       clausula schedule, o GCC usa schedule(static): blocos contiguos de
 *                       NUM_PASSOS / T iteracoes, um por thread. Todas as iteracoes custam o
 *                       mesmo, entao a divisao estatica ja e equilibrada.
 *   private x shared  : x e o ponto medio do retangulo atual. Cada thread precisa da sua copia
 *                       (private(x)); se x fosse compartilhado, uma thread sobrescreveria o x
 *                       de outra entre o calculo e o uso. passo e somente lido: pode ser shared.
 *   reducao           : cada thread acumula em uma copia privada de sum, iniciada em 0; no fim
 *                       da regiao paralela o OpenMP soma as copias em sum (reduction(+:sum)).
 *                       Sem isso, sum += ... e uma condicao de corrida (ler, somar, gravar).
 */
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define NUM_PASSOS 100000000L               /* 100.000.000 retangulos */
#define PI_REF 3.14159265358979323846       /* valor de referencia para o erro */

/* Versao do enunciado: parallel for + private(x) + reduction(+:sum). */
static double pi_reduction(long num_passos, double *segundos)
{
    double passo = 1.0 / (double) num_passos;
    double sum = 0.0;
    double x;
    long i;

    double inicio = omp_get_wtime();
    #pragma omp parallel for private(x) reduction(+:sum)
    for (i = 0; i < num_passos; i++) {
        x = (i + 0.5) * passo;              /* ponto medio do retangulo i */
        sum += 4.0 / (1.0 + x * x);         /* altura f(x); a largura entra no fim */
    }
    *segundos = omp_get_wtime() - inicio;
    return passo * sum;
}

/* Contraexemplo: sum compartilhada SEM reduction. Varias threads fazem ler-somar-gravar na mesma
 * variavel ao mesmo tempo e parcelas se perdem: o resultado fica errado e muda a cada execucao. */
static double pi_sem_reduction(long num_passos, double *segundos)
{
    double passo = 1.0 / (double) num_passos;
    double sum = 0.0;
    double x;
    long i;

    double inicio = omp_get_wtime();
    #pragma omp parallel for private(x)
    for (i = 0; i < num_passos; i++) {
        x = (i + 0.5) * passo;
        sum += 4.0 / (1.0 + x * x);         /* condicao de corrida proposital */
    }
    *segundos = omp_get_wtime() - inicio;
    return passo * sum;
}

/* Correta, mas lenta: atomic serializa cada soma em sum (100 milhoes de operacoes atomicas
 * disputando a mesma linha de cache). Mostra por que a reducao e o caminho certo. */
static double pi_atomic(long num_passos, double *segundos)
{
    double passo = 1.0 / (double) num_passos;
    double sum = 0.0;
    double x;
    long i;

    double inicio = omp_get_wtime();
    #pragma omp parallel for private(x)
    for (i = 0; i < num_passos; i++) {
        x = (i + 0.5) * passo;
        #pragma omp atomic
        sum += 4.0 / (1.0 + x * x);
    }
    *segundos = omp_get_wtime() - inicio;
    return passo * sum;
}

static void corrida(void)
{
    int threads = omp_get_max_threads();
    double t;
    double (*versoes[])(long, double *) = { pi_reduction, pi_sem_reduction, pi_atomic };
    const char *nomes[] = { "reduction(+:sum)", "sem reduction", "atomic" };

    printf("versao,threads,pi,erro,tempo_s\n");
    for (int v = 0; v < 3; v++) {
        double pi = versoes[v](NUM_PASSOS, &t);
        printf("%s,%d,%.15f,%.3e,%.6f\n", nomes[v], threads, pi, fabs(pi - PI_REF), t);
    }
}

int main(int argc, char **argv)
{
    double segundos;

    if (argc > 1 && strcmp(argv[1], "--corrida") == 0) {
        corrida();
        return 0;
    }

    double pi = pi_reduction(NUM_PASSOS, &segundos);
    int threads = omp_get_max_threads();

    if (argc > 1 && strcmp(argv[1], "--csv") == 0) {
        printf("%d,%.15f,%.3e,%.6f\n", threads, pi, fabs(pi - PI_REF), segundos);
        return 0;
    }

    printf("Integracao numerica de 4/(1+x^2) em [0, 1]\n");
    printf("  retangulos (num_passos) : %ld\n", NUM_PASSOS);
    printf("  threads OpenMP          : %d\n", threads);
    printf("  pi calculado            : %.15f\n", pi);
    printf("  pi de referencia        : %.15f\n", PI_REF);
    printf("  erro absoluto           : %.3e\n", fabs(pi - PI_REF));
    printf("  tempo (omp_get_wtime)   : %.4f s\n", segundos);
    return 0;
}
