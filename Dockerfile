# Ambiente de execucao do PB-TP2: GCC com OpenMP para os programas em C, Python 3.15 para os
# programas em Python e o editor VI (vim) para escrever o codigo dentro do container.
#
#     docker build -t pb-tp2 .
#     docker run --rm -it --cpus=$(nproc) -v "$PWD":/tp2 pb-tp2
#
# O codigo fica fora da imagem, montado em /tp2: o que se edita no vi do container e o que o host ve.
FROM python:3.15-slim-trixie

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LANG=C.UTF-8 \
    TERM=xterm-256color

# gcc + libgomp (OpenMP), make, vim (vi), procps (nproc, ps) e time (/usr/bin/time -v)
RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc libc6-dev libgomp1 make vim procps time \
 && rm -rf /var/lib/apt/lists/*

# Usuario sem privilegios com o mesmo UID do usuario do WSL: os arquivos gravados em /tp2
# continuam pertencendo ao dono da pasta no host.
ARG UID=1000
RUN useradd --create-home --uid "${UID}" --shell /bin/bash aluno
COPY --chown=aluno:aluno vimrc /home/aluno/.vimrc

# Prompt identificavel nas capturas de tela: deixa claro que o comando roda no container.
RUN echo 'PS1="\[\e[1;34m\][docker pb-tp2]\[\e[0m\] \[\e[1;32m\]\w\[\e[0m\] \$ "' >> /home/aluno/.bashrc

USER aluno
WORKDIR /tp2
CMD ["bash"]
