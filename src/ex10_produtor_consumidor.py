#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercicio 10 - produtor e consumidor com asyncio.Queue: monitor de batimentos cardiacos.

    python3 ex10_produtor_consumidor.py [--semente N]

Produtor (sensor)   : a cada 0,5 s gera um batimento aleatorio entre 40 e 180 bpm e o coloca na fila.
Consumidor (monitor): retira cada leitura da fila, analisa (leva um tempo variavel, como um monitor
                      real que valida e registra o sinal) e imprime ALERTA acima de 120 ou Normal.
A fila (asyncio.Queue(maxsize=10)) desacopla os dois: o sensor nao espera o monitor terminar a
analise anterior, e o monitor nao perde leituras que chegam enquanto analisa. Se o monitor
atrasar a ponto de a fila encher, o put() do sensor espera uma vaga (contrapressao), o que
impede que leituras nao processadas se acumulem sem limite.

Encerramento elegante: depois de DURACAO segundos, main() sinaliza parar (asyncio.Event). O sensor
termina a leitura em curso, coloca na fila uma SENTINELA (None) e sai. O monitor continua
consumindo ate encontrar a sentinela: nada do que ja entrou na fila e descartado, e as duas
tarefas terminam por conta propria, sem cancelamento.
"""
import asyncio
import json
import os
import random
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(RAIZ, 'resultados')

DURACAO = 10.0             # segundos de monitoramento
INTERVALO = 0.5            # um batimento a cada 0,5 s
LIMITE_ALERTA = 120        # acima disto, alerta
ANALISE = (0.2, 0.8)       # tempo de analise do monitor (media 0,5 s, igual ao ritmo do sensor)
SENTINELA = None

inicio = 0.0
eventos = []               # registro para o grafico do notebook


def agora():
    return time.perf_counter() - inicio


async def sensor(fila, parar):
    """Produtor: gera um batimento a cada INTERVALO segundos ate receber o sinal de parada."""
    leitura = 0
    while not parar.is_set():
        leitura += 1
        valor = random.randint(40, 180)
        await fila.put((leitura, valor, agora()))        # espera se a fila estiver cheia
        eventos.append({'tipo': 'produzido', 'leitura': leitura, 'valor': valor, 't': agora(),
                        'fila': fila.qsize()})
        print(f'[{agora():5.2f} s] sensor   -> leitura {leitura:>2}: {valor:>3} bpm   (fila: {fila.qsize():>2}/{fila.maxsize})')
        try:
            await asyncio.wait_for(parar.wait(), timeout=INTERVALO)   # dorme 0,5 s ou ate parar
        except TimeoutError:
            pass
    await fila.put(SENTINELA)                            # avisa o consumidor que acabou
    print(f'[{agora():5.2f} s] sensor   encerrado depois de {leitura} leituras')
    return leitura


async def monitor(fila):
    """Consumidor: analisa as leituras na ordem de chegada ate encontrar a sentinela."""
    analisadas = alertas = 0
    while True:
        item = await fila.get()
        if item is SENTINELA:
            fila.task_done()
            break
        leitura, valor, t_gerado = item
        await asyncio.sleep(random.uniform(*ANALISE))    # tempo de analise do sinal
        analisadas += 1
        espera = agora() - t_gerado
        if valor > LIMITE_ALERTA:
            alertas += 1
            print(f'[{agora():5.2f} s] monitor  ⚠️ ALERTA: Batimento em {valor}!  (leitura {leitura}, latencia {espera:.2f} s)')
        else:
            print(f'[{agora():5.2f} s] monitor  ✅ Normal: {valor}  (leitura {leitura}, latencia {espera:.2f} s)')
        eventos.append({'tipo': 'consumido', 'leitura': leitura, 'valor': valor, 't': agora(),
                        'latencia': espera, 'alerta': valor > LIMITE_ALERTA, 'fila': fila.qsize()})
        fila.task_done()
    print(f'[{agora():5.2f} s] monitor  encerrado: {analisadas} leituras analisadas, {alertas} alertas')
    return analisadas, alertas


async def main():
    global inicio
    inicio = time.perf_counter()
    fila = asyncio.Queue(maxsize=10)
    parar = asyncio.Event()
    print(f'Monitorando por {DURACAO:.0f} s (sensor a cada {INTERVALO} s, alerta acima de {LIMITE_ALERTA} bpm)\n')

    async with asyncio.TaskGroup() as tarefas:           # as duas tarefas rodam ao mesmo tempo
        t_sensor = tarefas.create_task(sensor(fila, parar))
        t_monitor = tarefas.create_task(monitor(fila))
        await asyncio.sleep(DURACAO)
        print(f'[{agora():5.2f} s] main     tempo esgotado: sinalizando parada')
        parar.set()
    # o TaskGroup so sai daqui quando as duas tarefas terminaram (encerramento limpo)

    produzidas = t_sensor.result()
    analisadas, alertas = t_monitor.result()
    total = agora()
    print(f'\nResumo: {produzidas} leituras produzidas, {analisadas} analisadas, {alertas} alertas, '
          f'fila final vazia: {fila.empty()}, tempo total {total:.2f} s')
    pendentes = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
    print(f'Tarefas pendentes depois do encerramento: {len(pendentes)}')

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'ex10_produtor_consumidor.json'), 'w', encoding='utf-8') as f:
        json.dump({'duracao_s': DURACAO, 'intervalo_s': INTERVALO, 'limite': LIMITE_ALERTA,
                   'analise_s': ANALISE, 'produzidas': produzidas, 'analisadas': analisadas,
                   'alertas': alertas, 'total_s': total, 'fila_vazia': fila.empty(),
                   'python': sys.version.split()[0], 'eventos': eventos}, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    if '--semente' in sys.argv:
        random.seed(int(sys.argv[sys.argv.index('--semente') + 1]))
    asyncio.run(main())
