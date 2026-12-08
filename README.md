<div align="center">

<img src="https://capsule-render.vercel.app/api?section=header&type=waving&color=0:1E3A8A,100:2A78D6&height=210&text=Paralelismo%2C%20Recurs%C3%A3o%20e%20Estruturas&fontSize=44&fontColor=ffffff&fontAlignY=36&desc=Projeto%20de%20Bloco%3A%20Ci%C3%AAncia%20da%20Computa%C3%A7%C3%A3o%20%C2%B7%20PB-TP2&descAlignY=58&descSize=17" width="100%" />

# ⚙️ Paralelismo, Recursão e Estruturas de Dados

**Doze exercícios abertos no VI e executados num container Docker: OpenMP, asyncio, QuickSort, QuickSelect, listas duplamente encadeadas, recursão e programação dinâmica**

<sub>PB-TP2 · Bloco Ciência da Computação · Trabalho individual</sub>

<br/>

[![Notebook](https://img.shields.io/badge/Notebook-relat%C3%B3rio%20completo%20executado-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](andre_becker_PB_TP2.ipynb)
[![Relatório](https://img.shields.io/badge/Relat%C3%B3rio-p%C3%A1gina%20online-2DA44E?style=for-the-badge&logo=githubpages&logoColor=white)](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/)
[![nbviewer](https://img.shields.io/badge/nbviewer-vers%C3%A3o%20renderizada-1E3A8A?style=for-the-badge&logo=jupyter&logoColor=white)](https://nbviewer.org/github/andrebecker84/dr5-pb-tp2-paralelismo-algoritmos/blob/main/andre_becker_PB_TP2.ipynb)

<br/>

[![Docker](https://img.shields.io/badge/Docker-29.10-2496ED?style=flat-square&logo=docker&logoColor=white)](#stack)
[![GCC](https://img.shields.io/badge/GCC-14.2%20%2B%20OpenMP-A42E2B?style=flat-square&logo=gnu&logoColor=white)](#stack)
[![Python](https://img.shields.io/badge/Python-3.15.2-3776AB?style=flat-square&logo=python&logoColor=white)](#stack)
[![vim](https://img.shields.io/badge/editor-vi%20(vim%209.1)-019733?style=flat-square&logo=vim&logoColor=white)](#stack)
[![License](https://img.shields.io/badge/license-source%20available-8957e5?style=flat-square)](LICENSE)

<br/>

<img src="evidencias/graficos/12_brilho_speedup.png" alt="Speedup do cálculo de pi e do ajuste de brilho em função do número de threads" width="860" />

<sub>O mesmo OpenMP em dois laços: o π é limitado pela CPU, o brilho pela memória.</sub>

</div>

---

<a id="indice"></a>

## 📚 Índice

| | O trabalho | | Entrega |
|:---:|---|:---:|---|
| 01 | [Visão geral](#visao-geral) | 05 | [Atendimento à rubrica](#atendimento) |
| 02 | [Resultados](#resultados) | 06 | [Estrutura do projeto](#estrutura) |
| 03 | [Stack](#stack) | 07 | [Referências](#referencias) |
| 04 | [Como executar](#como-executar) | 08 | [Licença](#licenca) |

---

<a id="visao-geral"></a>

## 💡 Visão geral

```mermaid
flowchart LR
    A["Dockerfile<br/>gcc · OpenMP · Python · vim"] --> B["container pb-tp2<br/>vi + execução em /tp2"]
    S["src/<br/>2 programas em C, 10 em Python"] --> B
    B --> D["resultados/<br/>CSV · JSON · texto"]
    D --> E["andre_becker_PB_TP2.ipynb<br/>tabelas, gráficos e análise"]
```

> **Bloco:** Ciência da Computação  
> **Disciplina:** DR5 · Projeto de Bloco: Ciência da Computação  
> **Trimestre:** 26E4  
> **Professor:** Ricardo Pires Mesquita  
> **Aluno:** André Luis Becker  
> **Turma:** GRLENGR2C2-N2-L1  
> **Modalidade:** Individual

> [!NOTE]
> **Dockerfile.** O enunciado cita um Dockerfile "fornecido pelo professor", que não veio no material do
> TP. O [`Dockerfile`](Dockerfile) deste projeto traz o mínimo que os exercícios exigem. Em outra imagem,
> bastam `gcc`, `libgomp` e `python3`.

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

---

<a id="resultados"></a>

## 📈 Resultados

| Exercício | Medida principal | Complexidade ou limite | Relatório |
|---|---|---|:---:|
| 1 · π com OpenMP | speedup 5,74× com 10 threads | limitado pela CPU | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex1) |
| 2 · downloads com asyncio | 4,47 s contra 31,7 s em sequência | tempo do maior download | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex2) |
| 3 · QuickSort | 533 µs em N = 1.000 (pior caso: 15,4 ms) | O(N log N) médio, O(N²) no pior caso | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex3) |
| 4 · QuickSelect | 78 µs em N = 1.000 (ordenar e indexar: 544 µs) | O(N) médio | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex4) |
| 5 · lista duplamente encadeada | inserir e excluir no meio: 0,48 µs com 512.000 linhas (vetor: 158 µs) | O(1) para ligar e desligar nós | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex5) |
| 6 · editor de linhas | comandos I, E, D, L, C, S, A e F. D e E no início: 8,9 µs com 64.000 linhas | O(n) para localizar a linha | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex6) |
| 7 · tamanho das pastas | total 5.965, conferido sem recursão. 31 ms para 284.160 itens | O(itens) | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex7) |
| 8 · régua | ordem 18: 262.143 marcas em 404 ms | O(2ⁿ) | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex8) |
| 9 · brilho 10.000 × 10.000 | speedup 4,17× com 10 threads | limitado pela memória | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex9) |
| 10 · produtor e consumidor | 20 leituras geradas e analisadas, 6 alertas | fila de 10 posições | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex10) |
| 11 · linha de montagem (2 linhas) | tempo mínimo 192, de 2.097.150 para 78 chamadas | O(2ⁿ) → O(n) | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex11) |
| 12 · linha de montagem (3 linhas) | tempo mínimo 191, de ≈ 43 min (estimado) para menos de 1 ms | O(3ⁿ) → O(n) | [ver](https://andrebecker84.github.io/dr5-pb-tp2-paralelismo-algoritmos/#ex12) |

<table>
<tr>
<td width="50%"><img src="evidencias/graficos/03_quicksort_tempo.png" alt="Tempo e comparações do QuickSort para N de 25 a 1000"><br/><sub><b>QuickSort</b> · o tempo segue N log N.</sub></td>
<td width="50%"><img src="evidencias/graficos/05_quickselect_tempo.png" alt="Tempo do QuickSelect para N de 25 a 1000"><br/><sub><b>QuickSelect</b> · o tempo cresce em linha reta com N.</sub></td>
</tr>
</table>

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

---

<a id="stack"></a>

## 🛠️ Stack

| Item | Uso |
|---|---|
| **Docker 29.10** (Ubuntu 26.04 no WSL2) | Container onde os programas são abertos no vi e executados. |
| **`python:3.15-slim-trixie`** | Imagem base (Debian 13), com um usuário sem privilégios. |
| **GCC 14.2 + OpenMP** | Exercícios 1 e 9. |
| **Python 3.15.2** | Os outros dez exercícios, só com a biblioteca padrão. |
| **vi (vim 9.1)** | Editor do container, onde cada código é aberto. |
| **Jupyter + matplotlib + NumPy** | Só no notebook, que lê `resultados/` e não refaz medições. |

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

---

<a id="como-executar"></a>

## ▶️ Como executar

No Linux ou no WSL, a partir da raiz do projeto:

```bash
docker build -t pb-tp2 .
chmod +x src/*.sh
docker run --rm -it -v "$PWD/src":/tp2 pb-tp2      # abre o container
```

Dentro do container:

```bash
make && ./ex01_pi                  # um exercício em C
python3 ex03_quicksort.py          # um exercício em Python
python3 desempenho_5a8.py          # medição dos exercícios 5 a 8
./executar_todos.sh                # os doze e a medição, em sequência
```

Os programas gravam em `src/resultados/`. A pasta `resultados/` da raiz guarda a execução usada no relatório.

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

---

<a id="atendimento"></a>

## 🎯 Atendimento à rubrica

| Grupo da rubrica | Exercícios | Código |
|---|---|---|
| 1 · assíncrono e paralelo | 1 e 2 | [`ex01_pi.c`](src/ex01_pi.c) · [`ex02_downloads.py`](src/ex02_downloads.py) |
| 2 · QuickSort e QuickSelect | 3 e 4 | [`ex03_quicksort.py`](src/ex03_quicksort.py) · [`ex04_quickselect.py`](src/ex04_quickselect.py) |
| 3 · listas encadeadas | 5 e 6 | [`ex05_lista_dupla.py`](src/ex05_lista_dupla.py) · [`ex06_editor.py`](src/ex06_editor.py) |
| 4 · recursão | 7 e 8 | [`ex07_tamanho_pastas.py`](src/ex07_tamanho_pastas.py) · [`ex08_regua.py`](src/ex08_regua.py) |
| 5 · paralelo em estruturas | 9 e 10 | [`ex09_brilho.c`](src/ex09_brilho.c) · [`ex10_produtor_consumidor.py`](src/ex10_produtor_consumidor.py) |
| 6 · programação dinâmica | 11 e 12 | [`ex11_linha_montagem.py`](src/ex11_linha_montagem.py) · [`ex12_linha_montagem_3.py`](src/ex12_linha_montagem_3.py) |

Cada exercício tem, no relatório, a tela do código no vi, a tela da execução no container, a explicação
da lógica e a análise de desempenho.

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

---

<a id="estrutura"></a>

## 📁 Estrutura do projeto

```text
.
├── andre_becker_PB_TP2.ipynb     relatório completo, executado
├── Dockerfile · vimrc            ambiente de execução
├── src/                          os doze exercícios, Makefile e scripts de execução
├── resultados/                   medições (CSV e JSON) e saídas em texto
├── evidencias/
│   ├── telas/                    capturas do terminal (Figuras 1 a 29)
│   └── graficos/                 gráficos do notebook em PNG
└── docs/                         página do relatório (GitHub Pages)
```

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

---

<a id="referencias"></a>

## 📖 Referências

- CHAPMAN, B.; JOST, G.; VAN DER PAS, R. *Using OpenMP*: portable shared memory parallel programming. Cambridge: MIT Press, 2008.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. *Algoritmos: teoria e prática*. Tradução da 2. ed. americana. Rio de Janeiro: Campus, 2002.
- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. *Algoritmos: teoria e prática*. Tradução da 3. ed. americana. Rio de Janeiro: Elsevier, 2012.
- KNUTH, D. E. *The art of computer programming*: volume 3: sorting and searching. 2. ed. Reading: Addison-Wesley, 1998.
- A lista completa está no fim do notebook.

<a id="licenca"></a>

## ⚖️ Licença

Código visível (*source-available*), somente leitura. Veja o [LICENSE](LICENSE).

<p align="right"><a href="#indice">⬆ voltar ao índice</a></p>

<img src="https://capsule-render.vercel.app/api?section=footer&type=waving&color=0:2A78D6,100:1E3A8A&height=110" width="100%" />
