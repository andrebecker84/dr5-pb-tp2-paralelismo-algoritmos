# Compila os dois programas em C do PB-TP2 (OpenMP) dentro do container.
#     make            compila ex01_pi e ex09_brilho
#     make clean      remove os binarios
CC      = gcc
CFLAGS  = -O2 -Wall -Wextra -fopenmp
LDLIBS  = -lm

all: ex01_pi ex09_brilho

ex01_pi: ex01_pi.c
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)

ex09_brilho: ex09_brilho.c
	$(CC) $(CFLAGS) $< -o $@ $(LDLIBS)

clean:
	rm -f ex01_pi ex09_brilho

.PHONY: all clean
