FROM ubuntu:22.04

RUN apt-get update && apt-get install -y socat && rm -rf /var/lib/apt/lists/*

RUN useradd -m ctf

WORKDIR /home/ctf

COPY ./mines ./chall
COPY ./flag.txt .
COPY ./entrypoint.sh .

USER root

RUN dpkg --add-architecture i386 && \
    apt-get update && \
    apt-get install -y libc6:i386

RUN chown -R root:root /home/ctf

# - Directory: root can write, others can only enter/list (755)
# - Binary/Script: root can write, others can only execute (755)
# - Libc/Flag: root can write, others can only read (444)
RUN chmod 755 /home/ctf && \
    chmod 755 /home/ctf/chall && \
    chmod 754 /home/ctf/entrypoint.sh && \
    chmod 444 /home/ctf/flag.txt

USER ctf
EXPOSE 5000

ENTRYPOINT ["./entrypoint.sh"]