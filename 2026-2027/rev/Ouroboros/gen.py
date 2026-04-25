#!/usr/bin/env python3
"""
Two-Pass RE Challenge Generator
Pass 1: Generate plaintext ASM → assemble AND link → extract resolved block bytes
Pass 2: XOR-encrypt those bytes → emit as db in final ASM

Requires: nasm, ld, objcopy on PATH
"""

import subprocess, sys, os, random, tempfile, struct

# ─────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────
FLAG         = "sudo{n0t_3v3ryth1ng_1s_st4t1c}"
FLAG_LEN     = len(FLAG)
TOTAL_BLOCKS = 34
assert FLAG_LEN == 30

def block_key(n):
    return (n ^ 0x11) & 0xFF

# ── Scramble execution order ──────────────────────────────────
rng       = random.Random(0xDEAD)
cmp_order = list(range(FLAG_LEN))
rng.shuffle(cmp_order)
full_exec = [0, 1] + [2 + i for i in cmp_order] + [32]

# ─────────────────────────────────────────────────────────────
# ENCODE HELPER  — easy to cross-check
# ─────────────────────────────────────────────────────────────
def encode_block(block_num, plaintext_bytes):
    """XOR each byte with block_key(block_num). Prints a verification table."""
    key = block_key(block_num)
    enc = bytes([b ^ key for b in plaintext_bytes])

    print(f"\n  block_{block_num:02d}  key=0x{key:02X}  ({len(plaintext_bytes)} bytes)",
          file=sys.stderr)
    print(f"  {'offset':>6}  {'plain':>5}  {'enc':>5}", file=sys.stderr)
    for i, (p, e) in enumerate(zip(plaintext_bytes, enc)):
        print(f"  {i:6d}  0x{p:02X}     0x{e:02X}", file=sys.stderr)

    return enc

# ─────────────────────────────────────────────────────────────
# BLOCK BODY DEFINITIONS
# ─────────────────────────────────────────────────────────────
def block_body(n):
    if n == 0:
        return [
            "    mov   rax, 1",
            "    mov   rdi, 1",
            "    lea   rsi, [rel prompt_str]",
            "    mov   rdx, prompt_len",
            "    syscall",
        ]
    elif n == 1:
        return [
            "    mov   rax, 0",
            "    xor   rdi, rdi",
            "    lea   rsi, [rel input_buf]",
            "    mov   rdx, 64",
            "    syscall",
        ]
    elif 2 <= n <= 31:
        ci = n - 2
        hx = ord(FLAG[ci])
        return [
            f"    movzx eax, byte [rel input_buf + {ci}]",
            f"    cmp   al,  0x{hx:02X}",
            f"    jne   decrypt_stub_33",
        ]
    elif n == 32:
        return [
            "    mov   rax, 1",
            "    mov   rdi, 1",
            "    lea   rsi, [rel correct_str]",
            "    mov   rdx, correct_len",
            "    syscall",
            "    mov   rax, 60",
            "    xor   rdi, rdi",
            "    syscall",
        ]
    elif n == 33:
        return [
            "    mov   rax, 1",
            "    mov   rdi, 1",
            "    lea   rsi, [rel wrong_str]",
            "    mov   rdx, wrong_len",
            "    syscall",
            "    mov   rax, 60",
            "    mov   rdi, 1",
            "    syscall",
        ]
    return []

# ─────────────────────────────────────────────────────────────
# ASM GENERATOR
# ─────────────────────────────────────────────────────────────
def gen_asm(enc_blocks=None):
    L = []
    def w(s=""): L.append(s)

    w("bits 64")
    w("global _start")
    w()
    w("section .data")
    w('    prompt_str  db  "Enter flag: "')
    w("    prompt_len  equ $ - prompt_str")
    w('    correct_str db  "Correct!", 0x0a')
    w("    correct_len equ $ - correct_str")
    w('    wrong_str   db  "Wrong!", 0x0a')
    w("    wrong_len   equ $ - wrong_str")
    w("    input_buf   times 64 db 0")
    w()
    w("section .text")
    w()
    w("_start:")
    w("    jmp   decrypt_stub_0")
    w()

    # xor_region helper — always plaintext, never inside a block
    w("xor_region:")
    w("    test  rcx, rcx")
    w("    jz    .xr_done")
    w(".xr_loop:")
    w("    xor   byte [rdi], al")
    w("    inc   rdi")
    w("    dec   rcx")
    w("    jnz   .xr_loop")
    w(".xr_done:")
    w("    ret")
    w()

    for n in range(TOTAL_BLOCKS):
        k = block_key(n)

        if n in full_exec:
            pos    = full_exec.index(n)
            next_n = full_exec[pos + 1] if (pos + 1) < len(full_exec) else None
        else:
            next_n = None

        w(f"; {'─'*60}")
        w(f"; Block {n:02d}  key=0x{k:02X}")
        w(f"; {'─'*60}")

        # ── Decrypt stub ──────────────────────────────────────
        w(f"decrypt_stub_{n}:")
        w(f"    lea   rdi, [rel block_{n}]")
        w(f"    mov   rcx, (block_{n}_end - block_{n})")
        w(f"    mov   al,  0x{k:02X}")
        w(f"    push  rdi")         # save block addr (xor_region clobbers rdi)
        w(f"    call  xor_region")
        w(f"    pop   rax")         # indirect jump forces pipeline flush
        w(f"    jmp   rax")
        w()

        # ── Block body ────────────────────────────────────────
        w(f"block_{n}:")
        if enc_blocks is None:
            for line in block_body(n):
                w(line)
        else:
            # emit pre-encrypted bytes — Ghidra sees garbage here
            data = enc_blocks[n]
            for i in range(0, len(data), 16):
                chunk  = data[i:i+16]
                db_str = ", ".join(f"0x{b:02X}" for b in chunk)
                w(f"    db {db_str}")
        w(f"block_{n}_end:")
        w()

        # ── Re-encrypt stub ───────────────────────────────────
        w(f"re_encrypt_stub_{n}:")
        w(f"    lea   rdi, [rel block_{n}]")
        w(f"    mov   rcx, (block_{n}_end - block_{n})")
        w(f"    mov   al,  0x{k:02X}")
        w(f"    call  xor_region")
        if next_n is not None:
            w(f"    jmp   decrypt_stub_{next_n}")
        w()

    return '\n'.join(L)

# ─────────────────────────────────────────────────────────────
# PASS 1: ASSEMBLE + LINK → EXTRACT RESOLVED BLOCK BYTES
# ─────────────────────────────────────────────────────────────
def assemble_link_extract(asm_src):
    """
    Assembles and LINKS the plaintext ASM so all relocations are resolved.
    Extracts block bytes directly from the linked ELF binary.
    Returns dict {block_num: bytes}
    """
    with tempfile.TemporaryDirectory() as tmp:
        asm_f = os.path.join(tmp, "p.asm")
        obj_f = os.path.join(tmp, "p.o")
        elf_f = os.path.join(tmp, "p_plain")

        with open(asm_f, 'w') as f:
            f.write(asm_src)

        # assemble
        r = subprocess.run(
            ["nasm", "-f", "elf64", asm_f, "-o", obj_f],
            capture_output=True, text=True
        )
        if r.returncode != 0:
            print("[NASM ERROR]\n" + r.stderr, file=sys.stderr)
            sys.exit(1)

        # link — omagic so .text is writable (needed at runtime too)
        r = subprocess.run(
            ["ld", "--omagic", obj_f, "-o", elf_f],
            capture_output=True, text=True
        )
        if r.returncode != 0:
            print("[LD ERROR]\n" + r.stderr, file=sys.stderr)
            sys.exit(1)

        # get symbol VMAs from linked binary
        nm = subprocess.run(
            ["nm", elf_f], capture_output=True, text=True, check=True
        ).stdout
        syms = {}
        for line in nm.splitlines():
            parts = line.split()
            if len(parts) >= 3:
                try:
                    syms[parts[-1]] = int(parts[0], 16)
                except ValueError:
                    pass

        # read the full linked ELF, extract .text load address
        with open(elf_f, 'rb') as f:
            elf = f.read()

        # parse ELF program headers to find .text segment load address + offset
        e_phoff   = struct.unpack_from('<Q', elf, 32)[0]
        e_phnum   = struct.unpack_from('<H', elf, 56)[0]
        e_phentsize = struct.unpack_from('<H', elf, 54)[0]

        text_vma    = None
        text_offset = None
        for i in range(e_phnum):
            ph = e_phoff + i * e_phentsize
            p_type   = struct.unpack_from('<I', elf, ph)[0]
            p_offset = struct.unpack_from('<Q', elf, ph + 8)[0]
            p_vaddr  = struct.unpack_from('<Q', elf, ph + 16)[0]
            p_flags  = struct.unpack_from('<I', elf, ph + 4)[0]
            if p_type == 1 and (p_flags & 0x1):  # PT_LOAD + executable
                text_vma    = p_vaddr
                text_offset = p_offset
                break

        if text_vma is None:
            print("[ERROR] Could not find executable segment in ELF", file=sys.stderr)
            sys.exit(1)

        # extract each block's resolved bytes
        blocks = {}
        for n in range(TOTAL_BLOCKS):
            s_vma = syms[f"block_{n}"]
            e_vma = syms[f"block_{n}_end"]
            s_off = text_offset + (s_vma - text_vma)
            e_off = text_offset + (e_vma - text_vma)
            blocks[n] = elf[s_off:e_off]

            # verify first few bytes look sane (not zeros/garbage)
            preview = ' '.join(f'{b:02X}' for b in blocks[n][:8])
            print(f"  block_{n:02d}: vma=0x{s_vma:08X}  {e_vma-s_vma:3d}B  [{preview}...]",
                  file=sys.stderr)

        return blocks

# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
print("[ Pass 1 ] Assembling + linking plaintext...", file=sys.stderr)
plain_asm    = gen_asm(enc_blocks=None)
plain_blocks = assemble_link_extract(plain_asm)

print("\n[ Encoding blocks ]", file=sys.stderr)
enc_blocks = {}
for n in range(TOTAL_BLOCKS):
    enc_blocks[n] = encode_block(n, plain_blocks[n])

print("\n[ Pass 2 ] Generating final ASM...", file=sys.stderr)
print(gen_asm(enc_blocks=enc_blocks))

print("\n[ Execution Order ]", file=sys.stderr)
print("  " + " → ".join(str(b) for b in full_exec), file=sys.stderr)
print("\n[ Build ]", file=sys.stderr)
print("  python3 gen.py > challenge.asm 2>debug.txt", file=sys.stderr)
print("  nasm -f elf64 challenge.asm -o challenge.o", file=sys.stderr)
print("  ld --omagic challenge.o -o challenge", file=sys.stderr)
