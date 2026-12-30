#!/usr/bin/env python3
"""Desempacota UPX modificado emulando o stub com Unicorn até o OEP."""
import struct, sys
from unicorn import *
from unicorn.x86_const import *

def unpack(path, out):
    d = open(path, 'rb').read()
    pe = struct.unpack_from('<I', d, 0x3c)[0]
    opt = pe + 24
    ep = struct.unpack_from('<I', d, opt + 16)[0]
    base = struct.unpack_from('<I', d, opt + 28)[0]
    size_img = struct.unpack_from('<I', d, opt + 56)[0]
    nsec = struct.unpack_from('<H', d, pe + 6)[0]
    osz = struct.unpack_from('<H', d, pe + 20)[0]
    secs = []
    off = opt + osz
    for i in range(nsec):
        vs, va, rs, rp = struct.unpack_from('<IIII', d, off + 8)
        secs.append((va, vs, rp, rs)); off += 40
    print(path, 'base', hex(base), 'ep', hex(ep), 'size', hex(size_img), 'secs', [(hex(a),hex(b)) for a,b,_,_ in secs])

    mu = Uc(UC_ARCH_X86, UC_MODE_32)
    img_size = (size_img + 0xfff) & ~0xfff
    mu.mem_map(base, img_size)
    mu.mem_write(base, d[:0x400])
    for va, vs, rp, rs in secs:
        if rs:
            mu.mem_write(base + va, d[rp:rp+rs])
    stack = 0x7f000000
    mu.mem_map(stack, 0x100000)
    mu.reg_write(UC_X86_REG_ESP, stack + 0xf0000)
    # sentinel area for fake API
    fake = 0x70000000
    mu.mem_map(fake, 0x10000)
    # fill IAT with sentinels: parse imports
    imp_rva = struct.unpack_from('<I', d, opt + 96 + 8)[0]
    def r2o(rva):
        for va, vs, rp, rs in secs:
            if va <= rva < va + max(vs, rs): return rp + (rva - va)
        return rva
    api_by_addr = {}
    addr_by_name = {}
    nxt = fake
    o = r2o(imp_rva)
    while True:
        ilt, _, _, name_rva, iat = struct.unpack_from('<IIIII', d, o)
        if ilt == 0 and name_rva == 0: break
        fo = r2o(ilt or iat); slot = iat
        while True:
            v = struct.unpack_from('<I', d, fo)[0]
            if v == 0: break
            if v & 0x80000000: fn = f'ord{v&0xffff}'
            else:
                no = r2o(v) + 2; fn = d[no:d.index(b'\0', no)].decode()
            mu.mem_write(base + slot, struct.pack('<I', nxt))
            api_by_addr[nxt] = fn; addr_by_name[fn] = nxt; nxt += 16
            fo += 4; slot += 4
        o += 20
    print('apis stub:', api_by_addr)

    state = {'oep': None, 'calls': []}
    sec0_lo, sec0_hi = base + secs[0][0], base + secs[0][0] + secs[0][1]

    def hook(mu, address, size, data):
        if sec0_lo <= address < sec0_hi:
            state['oep'] = address
            mu.emu_stop(); return
        if fake <= address < fake + 0x10000:
            fn = api_by_addr.get(address, '?')
            esp = mu.reg_read(UC_X86_REG_ESP)
            ret = struct.unpack('<I', mu.mem_read(esp, 4))[0]
            args = struct.unpack('<4I', mu.mem_read(esp + 4, 16))
            state['calls'].append(fn)
            if fn == 'LoadLibraryA':
                s = bytes(mu.mem_read(args[0], 64)).split(b'\0')[0].decode(errors='replace')
                print('LoadLibraryA', s)
                mu.reg_write(UC_X86_REG_EAX, 0x71000000)
                mu.reg_write(UC_X86_REG_ESP, esp + 4 + 4)
            elif fn == 'GetProcAddress':
                if args[1] >> 16:
                    s = bytes(mu.mem_read(args[1], 64)).split(b'\0')[0].decode(errors='replace')
                else:
                    s = f'ord{args[1]}'
                if s not in addr_by_name:
                    a = fake + 0x8000 + len(addr_by_name) * 16
                    addr_by_name[s] = a; api_by_addr[a] = s
                mu.reg_write(UC_X86_REG_EAX, addr_by_name[s])
                mu.reg_write(UC_X86_REG_ESP, esp + 4 + 8)
            elif fn == 'ExitProcess':
                print('ExitProcess', args[0]); mu.emu_stop(); return
            else:
                # generic: return 1, pop 0 args (stdcall unknown) - only reached after OEP normally
                print('other api', fn)
                mu.reg_write(UC_X86_REG_EAX, 1)
                mu.reg_write(UC_X86_REG_ESP, esp + 4)
            mu.reg_write(UC_X86_REG_EIP, ret)

    mu.hook_add(UC_HOOK_CODE, hook)
    try:
        mu.emu_start(base + ep, 0, count=200_000_000)
    except UcError as e:
        print('emu error', e, 'eip', hex(mu.reg_read(UC_X86_REG_EIP)))
    print('OEP', hex(state['oep']) if state['oep'] else None, 'calls', len(state['calls']))
    if not state['oep']:
        return False
    img = bytes(mu.mem_read(base, size_img))
    open(out + '.dump.bin', 'wb').write(img)
    # rebuild PE: sections raw = virtual content
    hdr = bytearray(d[:0x400])
    # entry point = OEP RVA
    struct.pack_into('<I', hdr, opt + 16, state['oep'] - base)
    # fix section headers: raw ptr/size aligned 0x200
    outb = bytearray(hdr)
    raw_ptr = 0x400
    for i, (va, vs, rp, rs) in enumerate(secs):
        raw_size = (vs + 0x1ff) & ~0x1ff
        so = opt + osz + i * 40
        struct.pack_into('<I', outb, so + 16, raw_size)
        struct.pack_into('<I', outb, so + 20, raw_ptr)
        raw_ptr += raw_size
    for va, vs, rp, rs in secs:
        chunk = img[va:va+vs]
        chunk += b'\0' * (((vs + 0x1ff) & ~0x1ff) - vs)
        outb += chunk
    open(out, 'wb').write(outb)
    print('wrote', out, len(outb))
    return True

if __name__ == '__main__':
    ok = unpack(sys.argv[1], sys.argv[2])
    sys.exit(0 if ok else 1)
