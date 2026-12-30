# Casa dos Artistas — Digest 08 (12 funções)

Fonte: `docs/wave4/data/digest-08.txt`. Análise baseada apenas no digest (assinaturas, chamadas, locais). Sem strings disponíveis, classificações são inferências.

## Funções

1. **0x1006ba50** (size=1747) — `__thiscall (int param_1, int param_2)`  
   - Provável função: processamento de estrutura/objeto com muitos vetores float e índices (locais `float*`, `uint`); chama helpers de baixo nível (0x1000c180/0x1000c190, 0x1000d150) e rotinas 0x10010xxx/0x10011150, além de 0x1003a3f0, 0x10058760, 0x10060310.  
   - Sistema: **avatar/cena** (manipulação geométrica/transformações).

2. **0x10070da0** (size=1400) — `undefined4 (undefined4, int, char)`  
   - Provável função: processamento recursivo de dados com shorts e floats, chamando 0x1006b2d0/0x1006c210 e variantes 0x10070c60/0x10070d00; auto-recursão.  
   - Sistema: **cena** (malha/índices/render).

3. **0x10072b00** (size=1348) — `__thiscall (int, int)`  
   - Provável função: atualização com floats, bytes e chamadas 0x10049410/0x10049570, 0x10053b90/0x10053bb0, 0x10019cf0; auto-recursão.  
   - Sistema: **avatar** (animação/ossos).

4. **0x10070750** (size=1287) — `undefined4 (undefined4, int)`  
   - Provável função: processamento recursivo de malha com shorts/floats e helpers 0x1006b2d0/0x1006c210/0x10070c60/0x10070d00.  
   - Sistema: **cena**.

5. **0x100713c0** (size=1210) — `undefined4 (undefined4, int, char)`  
   - Provável função: transformação de vértices (arrays de float locais, shorts) com helpers 0x1006b2d0/0x1006c210; auto-recursão.  
   - Sistema: **cena**.

6. **0x10070320** (size=1021) — `undefined4 (int)`  
   - Provável função: preparação/setup de malha/índices (shorts, ponteiros) com 0x1006b2d0/0x1006c210 e 0x10071ae0; auto-recursão.  
   - Sistema: **cena**.

7. **0x10073360** (size=1017) — `__thiscall (int, undefined4*, int*)`  
   - Provável função: travessia/iteração de estrutura encadeada (ponteiros `int*`), com 0x10073b00 e rotinas 0x1008cbab/0x1008cc47/0x1008cc5c; auto-recursão.  
   - Sistema: **runtime/utilidade** (container/iterador).

8. **0x10072450** (size=930) — `__fastcall (int)`  
   - Provável função: atualização de avatar/animação com floats, `ushort*`, bytes; chama 0x1000c180, 0x10019cf0, 0x1005c310, 0x10073090/0x100731b0/0x10073330; auto-recursão.  
   - Sistema: **avatar**.

9. **0x1006f6c0** (size=877) — `__thiscall (int, void*, uint, undefined4)`  
   - Provável função: gerenciamento de buffer/vetor (reserva/capacidade, cálculo com stride 100); chama 0x1006f2a0/0x1006f2e0, 0x1006feb0, 0x10070020; auto-recursão.  
   - Sistema: **runtime/utilidade**.

10. **0x10068570** (size=824) — `__thiscall (int, float)`  
    - Provável função: atualização dependente de tempo (param float) com ponteiros/floats e helpers 0x100688b0/0x100688e0/0x10068930/0x10068980/0x100689b0/0x10069780/0x1006ae70; auto-recursão.  
    - Sistema: **avatar/cena**.

11. **0x1006d600** (size=816) — `__thiscall (int, undefined4*, uint, undefined4*)`  
    - Provável função: inserção/cópia em container com stride 12 (0xc); auto-recursão e 0x1008cc5c.  
    - Sistema: **runtime/utilidade**.

12. **0x1006d2b0** (size=784) — `__thiscall (int, undefined4*, uint, undefined4*)`  
    - Provável função: crescimento/reserva de container com stride 84 (0x54); auto-recursão e 0x1008cc5c.  
    - Sistema: **runtime/utilidade**.
