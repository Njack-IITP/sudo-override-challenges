FROM ubuntu:22.04

RUN apt-get update && apt-get install -y socat && rm -rf /var/lib/apt/lists/*

RUN useradd -m ctf

WORKDIR /home/ctf

COPY ./archivist ./chall
COPY ./flag.txt .
COPY ./libc.so.6 .
COPY ./entrypoint.sh .
COPY ./ld-linux-x86-64.so.2 .

USER root

RUN chown -R root:root /home/ctf

# - Directory: root can write, others can only enter/list (755)
# - Binary/Script: root can write, others can only execute (755)
# - Libc/Flag: root can write, others can only read (444)
RUN chmod 755 /home/ctf && \
    chmod 755 /home/ctf/chall && \
    chmod 754 /home/ctf/entrypoint.sh && \
    chmod 444 /home/ctf/libc.so.6 && \
    chmod 444 /home/ctf/flag.txt && \
    chmod 755 /home/ctf/ld-linux-x86-64.so.2

USER ctf
EXPOSE 5000

ENTRYPOINT ["./entrypoint.sh"]