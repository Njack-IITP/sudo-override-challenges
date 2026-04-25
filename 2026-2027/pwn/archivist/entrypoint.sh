#!/bin/sh

ulimit -t 60
# Limit max memory (KB) - 64MB is plenty for most SROP/Pwn
ulimit -m 65536
# Limit core dump size (prevents filling up disk)
ulimit -c 0

exec socat -T 30 -d TCP-LISTEN:5000,reuseaddr,fork EXEC:"./ld-linux-x86-64.so.2 --library-path /home/ctf ./chall",stderr