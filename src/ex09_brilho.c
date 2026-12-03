/*
 * Exercicio 9 - ajuste de brilho em uma imagem 10.000 x 10.000 com OpenMP.
 *
 *     gcc -O2 -Wall -fopenmp ex09_brilho.c -o ex09_brilho
 *     ./ex09_brilho [saida.csv]
 *
 * 1. Cria uma matriz dinamica N x N (vetor de N ponteiros, uma linha alocada por vez) e a preenche
 *    com pixels aleatorios de 0 a 255.
 * 2. Soma BRILHO a cada pixel, saturando em 255 (um pixel nao passa do branco), gravando em uma
 *    segunda matriz: a original fica intacta e todas as execucoes partem dos mesmos dados.
 * 3. Mede a versao sem OpenMP (laco comum) e a versao com "#pragma omp parallel for" com 1, 2, 4...
 *    threads, REPETICOES vezes cada, e confere que todas produzem a mesma imagem (soma de controle).
 *
 * Paralelizacao: o laco externo (linhas) e repartido entre as threads; cada thread percorre linhas
 * inteiras, que sao contiguas na memoria. A matriz e compartilhada (shared): todas as threads leem
 * a mesma origem e gravam no mesmo destino, mas em linhas diferentes, entao nao ha conflito. Os
 * indices i e j sao privados (private): cada thread anda com os seus.
 */
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>

#define N 10000             /* 10.000 x 10.000 = 100 milhoes de pixels */
#define BRILHO 40           /* valor somado a cada pixel */
#define REPETICOES 5        /* cada tempo registrado e a mediana de 5 execucoes */
#define SEMENTE 2026u

static int **criar_matriz(int n)
{
    int **m = malloc((size_t) n * sizeof *m);
    if (!m) { perror("malloc"); exit(1); }
    for (int i = 0; i < n; i++) {
        m[i] = malloc((size_t) n * sizeof **m);
        if (!m[i]) { perror("malloc"); exit(1); }
    }
    return m;
}

static void liberar_matriz(int **m, int n)
{
    for (int i = 0; i < n; i++)
        free(m[i]);
    free(m);
}

static void preencher(int **m, int n, unsigned semente)
{
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            m[i][j] = rand_r(&semente) % 256;
}

static inline int satura(int v)
{
    return v > 255 ? 255 : (v < 0 ? 0 : v);
}

/* Sem OpenMP: um laco comum, um pixel por vez, em uma unica thread. */
static void brilho_sequencial(int **origem, int **destino, int n, int brilho)
{
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            destino[i][j] = satura(origem[i][j] + brilho);
}

/* Com OpenMP: as linhas (laco externo) sao repartidas entre as threads. default(none) obriga a
 * declarar o escopo de toda variavel usada na regiao paralela: nada fica compartilhado por engano. */
static void brilho_paralelo(int **origem, int **destino, int n, int brilho)
{
    int i, j;
    #pragma omp parallel for default(none) shared(origem, destino, n, brilho) private(i, j)
    for (i = 0; i < n; i++)
        for (j = 0; j < n; j++)
            destino[i][j] = satura(origem[i][j] + brilho);
}

static long long soma_controle(int **m, int n)
{
    long long s = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            s += m[i][j];
    return s;
}

static int compara(const void *a, const void *b)
{
    double x = *(const double *) a, y = *(const double *) b;
    return (x > y) - (x < y);
}

static double mediana(double *v, int k)
{
    qsort(v, k, sizeof *v, compara);
    return k % 2 ? v[k / 2] : (v[k / 2 - 1] + v[k / 2]) / 2.0;
}

int main(int argc, char **argv)
{
    FILE *csv = argc > 1 ? fopen(argv[1], "w") : NULL;
    int max_threads = omp_get_num_procs();
    double t[REPETICOES];

    printf("Matriz %d x %d de int (%.0f MiB por matriz), brilho +%d, mediana de %d execucoes\n",
           N, N, (double) N * N * sizeof(int) / (1024 * 1024), BRILHO, REPETICOES);
    printf("Processadores disponiveis no container: %d\n\n", max_threads);

    double t0 = omp_get_wtime();
    int **origem = criar_matriz(N);
    int **destino = criar_matriz(N);
    preencher(origem, N, SEMENTE);
    printf("Geracao dos dados (alocacao + preenchimento): %.2f s\n", omp_get_wtime() - t0);
    long long controle_origem = soma_controle(origem, N);

    /* --- sem OpenMP --- */
    for (int r = 0; r < REPETICOES; r++) {
        double inicio = omp_get_wtime();
        brilho_sequencial(origem, destino, N, BRILHO);
        t[r] = omp_get_wtime() - inicio;
    }
    long long referencia = soma_controle(destino, N);
    double t_seq = mediana(t, REPETICOES);

    printf("Soma dos pixels: origem %lld -> destino %lld (media %.2f -> %.2f)\n\n",
           controle_origem, referencia, (double) controle_origem / ((double) N * N),
           (double) referencia / ((double) N * N));
    printf("%-14s %8s %11s %9s %10s  %s\n", "versao", "threads", "tempo", "speedup", "eficiencia",
           "imagem");
    printf("%-14s %8d %9.4f s %8.2fx %9.0f%%  %s\n", "sem OpenMP", 1, t_seq, 1.0, 100.0, "referencia");
    if (csv) {
        fprintf(csv, "versao,threads,tempo_s,speedup,eficiencia,soma_controle\n");
        fprintf(csv, "sem OpenMP,1,%.6f,1.0,1.0,%lld\n", t_seq, referencia);
    }

    /* --- com OpenMP: 1, 2, 4, 6, 8 ... ate o numero de processadores --- */
    int lista[16], q = 0;
    for (int k = 1; k <= max_threads && q < 16; k = (k < 2 ? k + 1 : k + 2))
        lista[q++] = k;
    if (lista[q - 1] != max_threads && q < 16)
        lista[q++] = max_threads;

    int tudo_igual = 1;
    for (int k = 0; k < q; k++) {
        omp_set_num_threads(lista[k]);
        for (int r = 0; r < REPETICOES; r++) {
            double inicio = omp_get_wtime();
            brilho_paralelo(origem, destino, N, BRILHO);
            t[r] = omp_get_wtime() - inicio;
        }
        double tp = mediana(t, REPETICOES);
        long long s = soma_controle(destino, N);
        int igual = s == referencia;
        tudo_igual &= igual;
        printf("%-14s %8d %9.4f s %8.2fx %9.0f%%  %s\n", "com OpenMP", lista[k], tp, t_seq / tp,
               100.0 * t_seq / tp / lista[k], igual ? "identica" : "DIFERENTE");
        if (csv)
            fprintf(csv, "com OpenMP,%d,%.6f,%.4f,%.4f,%lld\n", lista[k], tp, t_seq / tp,
                    t_seq / tp / lista[k], s);
    }

    printf("\nTodas as versoes produziram a mesma imagem: %s\n", tudo_igual ? "sim" : "NAO");
    if (csv) {
        fclose(csv);
        printf("Resultados gravados em %s\n", argv[1]);
    }
    liberar_matriz(origem, N);
    liberar_matriz(destino, N);
    return tudo_igual ? 0 : 1;
}
