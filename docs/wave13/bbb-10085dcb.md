# Relatório de tradução — `FUN_10085dcb`

## Nome provável (inferência)

**`Sound_CreateOrLoad` / provável equivalente a `bbLoadSound` ou `bbCreateSound`** do runtime Blitz3D.  
A função aloca um slot de som, chama um driver de baixo nível (`DAT_100d1204`) para criar/carregar o buffer, registra o buffer no slot e retorna o índice do slot (`uVar3`) ou `-1` em falha.

> Marcação: nome exato não confirmável só pelo decompilado; inferido pelo padrão de alocação de slot, criação de buffer de áudio, flags e retorno de handle.

---

## Assinatura inferida

```c
uint Sound_CreateOrLoad(
    void* param_1,   // origem do som: provável nome de arquivo OU contagem de samples
    uint  param_2,   // bitmask de flags/modo
    uint  param_3,   // seletor de formato/frequência (0x10/0x20/0x30/0x40)
    uint  param_4    // máscara auxiliar para seleção de modo de hardware
);
```

Retorno:

- índice do slot de som em sucesso;
- `0xFFFFFFFF` em erro.

---

## Visão geral passo a passo

1. **Inicializa estado local**:
   - `local_20 = 0xC`;
   - `local_1c = 0`;
   - `local_5` recebe `0x10` se `param_2 & 0x80`, senão `0`;
   - `local_18 = (param_2 & 0x80) == 0` (calculado, mas não usado no trecho).

2. **Define bit de hardware (`0x80`) em `local_5`** se:
   - `param_2 & 0x8000 == 0`; e
   - `param_2 & 0x4000 != 0` ou `DAT_100feae8 != 0x8000`.

3. **Valida e mapeia `param_2 & 3`** para `local_10`:
   - `0 -> 0x80000000`
   - `1 -> 0x40000000`
   - `2 -> 0xC0000000`
   - outro valor: erro `EINVAL`.

4. **Valida e mapeia `param_3`** para `local_14`:
   - `0x10 -> 0`
   - `0x20 -> 1`
   - `0x30 -> 2`
   - `0x40 -> 3`
   - outro valor: erro `EINVAL`.

5. **Valida e mapeia `param_2 & 0x700`** para `local_c`:
   - `0x000` ou `0x400 -> 3`
   - `0x100 -> 4`
   - `0x200` ou `0x600 -> 5`
   - `0x300 -> 2`
   - `0x500` ou `0x700 -> 1`
   - outro valor: erro `EINVAL`.

6. **Monta `uVar2`**, flags auxiliares do driver:
   - base `0x80`;
   - se `param_2 & 0x100` e `(~DAT_100fe808 & param_4 & 0x80) == 0`, então `uVar2 = 1`;
   - se `param_2 & 0x40`: `uVar2 |= 0x4000000` e `local_10 |= 0x10000`;
   - se `param_2 & 0x1000`: `uVar2 |= 0x100`;
   - se `param_2 & 0x20`: `uVar2 |= 0x8000000`;
   - senão, se `param_2 & 0x10`: `uVar2 |= 0x10000000`.

7. **Aloca slot de som** via `FUN_10085761()`:
   - se retornar `-1`, define erro `0x18` e retorna `-1`.

8. **Chama driver de áudio**:
   ```c
   iVar5 = DAT_100d1204(param_1, local_10, local_14, &local_20, local_c, uVar2, 0);
   ```
   `local_20/local_1c` formam um valor de 64 bits possivelmente preenchido pelo driver (inferência: tamanho/quantidade de samples).

9. **Se o buffer foi criado com sucesso (`iVar5 != -1`)**:
   - consulta status via `DAT_100d11ac(iVar5)`;
   - se status for `0`, libera buffer via `DAT_100d10e8(iVar5)` e segue para erro;
   - se status for `2`, marca `local_5 |= 0x40`;
   - se status for `3`, marca `local_5 |= 0x08`;
   - registra buffer no slot com `FUN_10085884(uVar3, iVar5)`;
   - calcula posição na tabela: `iVar5 = (uVar3 & 0x1F) * 0x24`;
   - salva temporariamente `param_1 byte alto = local_5 & 0x48`;
   - marca entrada da tabela como `local_5 | 1`.

10. **Tratamento especial de hardware**:
    Se `local_5` não tem bits `0x48`, tem bit `0x80` e `param_2 & 2`:
    - executa operações de arquivo/fluxo no slot (`FUN_1007fae7`, `FUN_1008080a`, `FUN_10086cfa`);
    - se falhar, libera com `FUN_1007fcd8(uVar3)` e retorna `-1`;
    - se sucesso, segue.

11. **Caminho de sucesso normal**:
    - retorno = `uVar3`;
    - se `param_1 byte alto == 0` e `param_2 & 8`, marca bit `0x20` na entrada da tabela.

12. **Em falha de buffer/status**:
    - obtém erro com `DAT_100d1188()`;
    - registra via `FUN_1007aace(uVar6)`;
    - retorno = `-1`.

13. **Finalização**:
    - chama `FUN_10085a20(uVar3)` (inferência: desbloqueio/liberação auxiliar do slot);
    - retorna resultado.

---

## Globais e estruturas inferidas

### Globais

| Símbodo decompilado | Uso inferido |
|---|---|
| `DAT_100feae8` | Configuração global de áudio; comparada com `0x8000` para permitir bit de hardware. |
| `DAT_100fe808` | Máscara de capacidades de hardware; usada com `param_4 & 0x80`. |
| `DAT_1012f820` | Base de array de chunks da tabela de sons. |
| `DAT_100d1204` | Ponteiro de função do driver: cria/carrega buffer de som. |
| `DAT_100d11ac` | Ponteiro de função do driver: consulta status do buffer (`0`, `2`, `3`). |
| `DAT_100d10e8` | Ponteiro de função do driver: libera buffer. |
| `DAT_100d1188` | Ponteiro de função do driver: obtém último erro. |

### Tabela de sons (`DAT_1012f820`)

Acesso:

```c
chunk = DAT_1012f820[uVar3 >> 5];
entry = chunk + 4 + (uVar3 & 0x1F) * 0x24;
```

Inferências:

- cada chunk contém 32 entradas;
- cada entrada tem tamanho `0x24` (36 bytes);
- há 4 bytes de cabeçalho por chunk;
- o byte de status/flags fica em `entry + 0` (na expressão `*(byte *)(entry)`).

Bits observados no byte de status:

| Bit | Significado inferido |
|---|---|
| `0x01` | slot criado/válido |
| `0x08` | status do buffer foi `3` |
| `0x10` | som 3D (`param_2 & 0x80`) |
| `0x20` | marcado se `param_1 byte alto == 0` e `param_2 & 8` |
| `0x40` | status do buffer foi `2` |
| `0x80` | hardware (condição com `DAT_100feae8`/`param_2`) |

---

## Parâmetros — bits de `param_2` inferidos

| Bit/máscara | Efeito |
|---|---|
| `0x03` | Seleciona `local_10` (`0`, `1`, `2`). |
| `0x04` / `0x08` | Usados em condições de marcação da tabela. |
| `0x10` | Se `0x20` não estiver ativo, adiciona `0x10000000` a `uVar2`. |
| `0x20` | Adiciona `0x8000000` a `uVar2`. |
| `0x40` | Adiciona `0x4000000` a `uVar2` e seta bit `0x10000` em `local_10`. |
| `0x80` | Marca som como 3D (`local_5 |= 0x10`). |
| `0x100` | Pode trocar `uVar2` inicial de `0x80` para `1`, dependendo de `param_4` e `DAT_100fe808`. |
| `0x700` | Seleciona `local_c` (1 a 5). |
| `0x1000` | Adiciona `0x100` a `uVar2`. |
| `0x4000` | Influencia bit de hardware. |
| `0x8000` | Influencia bit de hardware. |

---

## Chamadas importantes

| Função | Uso inferido |
|---|---|
| `FUN_1007ab41` / `FUN_1007ab4a` | Acesso a `errno`/`_doserrno`; usados para erro `EINVAL`. |
| `FUN_10085761` | Aloca slot de som. |
| `DAT_100d1204` | Driver: cria/carrega buffer. |
| `DAT_100d11ac` | Driver: status do buffer. |
| `DAT_100d10e8` | Driver: libera buffer. |
| `DAT_100d1188` | Driver: último erro. |
| `FUN_1007aace` | Registra erro no runtime Blitz3D. |
| `FUN_10085884` | Registra buffer no slot. |
| `FUN_1007fae7` | Operação de arquivo/fluxo: provável seek. |
| `FUN_1008080a` | Operação de arquivo/fluxo: provável read. |
| `FUN_10086cfa` | Operação de arquivo/fluxo: provável processamento/validação. |
| `FUN_1007fcd8` | Libera/fecha slot em falha. |
| `FUN_10085a20` | Finalização/desbloqueio do slot. |

---

## Pseudocódigo limpo

```c
uint Sound_CreateOrLoad(void* param_1, uint param_2, uint param_3, uint param_4)
{
    bool not3D = (param_2 & 0x80) == 0;

    uint local_20 = 0xC;
    uint local_1c = 0;          // parte alta de valor 64 bits usado pelo driver
    byte local_5 = (param_2 & 0x80) ? 0x10 : 0;
    uint local_18 = not3D ? 1 : 0;   // calculado, mas não usado no trecho

    if (!(param_2 & 0x8000) &&
        ((param_2 & 0x4000) || (DAT_100feae8 != 0x8000))) {
        local_5 |= 0x80;        // hardware
    }

    uint local_10;
    switch (param_2 & 3) {
        case 0: local_10 = 0x80000000; break;
        case 1: local_10 = 0x40000000; break;
        case 2: local_10 = 0xC0000000; break;
        default:
            *errno() = 0x16;    // EINVAL
            *_doserrno() = 0;
            return 0xFFFFFFFF;
    }

    int local_14;
    switch (param_3) {
        case 0x10: local_14 = 0; break;
        case 0x20: local_14 = 1; break;
        case 0x30: local_14 = 2; break;
        case 0x40: local_14 = 3; break;
        default:
            *errno() = 0x16;
            *_doserrno() = 0;
            return 0xFFFFFFFF;
    }

    uint tmp = param_2 & 0x700;
    int local_c;
    if (tmp == 0x000 || tmp == 0x400) local_c = 3;
    else if (tmp == 0x100) local_c = 4;
    else if (tmp == 0x200 || tmp == 0x600) local_c = 5;
    else if (tmp == 0x300) local_c = 2;
    else if (tmp == 0x500 || tmp == 0x700) local_c = 1;
    else {
        *errno() = 0x16;
        *_doserrno() = 0;
        return 0xFFFFFFFF;
    }

    uint uVar2 = 0x80;
    if ((param_2 & 0x100) && ((~DAT_100fe808 & param_4 & 0x80) == 0)) {
        uVar2 = 1;
    }
    if (param_2 & 0x40) {
        uVar2 |= 0x4000000;
        local_10 = (local_10 & 0xFF000000) | 0x00010000;
    }
    if (param_2 & 0x1000) {
        uVar2 |= 0x100;
    }
    if (param_2 & 0x20) {
        uVar2 |= 0x8000000;
    } else if (param_2 & 0x10) {
        uVar2 |= 0x10000000;
    }

    uint slot = FUN_10085761();
    if (slot == 0xFFFFFFFF) {
        *errno() = 0x18;
        *_doserrno() = 0;
        return 0xFFFFFFFF;
    }

    int buffer = DAT_100d1204(param_1, local_10, local_14, &local_20, local_c, uVar2, 0);

    uint result = 0xFFFFFFFF;

    if (buffer != -1) {
        int status = DAT_100d11ac(buffer);

        if (status != 0) {
            if (status == 2) local_5 |= 0x40;
            else if (status == 3) local_5 |= 0x08;

            FUN_10085884(slot, buffer);

            int entryOffset = (slot & 0x1F) * 0x24;
            byte tempStatus = local_5 & 0x48;

            byte* entry = (byte*)(DAT_1012f820[slot >> 5] + 4 + entryOffset);
            *entry = local_5 | 1;

            int hardwareSpecial = 0;
            if (((local_5 & 0x48) == 0) &&
                ((local_5 & 0x80) != 0) &&
                (param_2 & 2)) {
                hardwareSpecial = 1;
            }

            if (hardwareSpecial) {
                int seekResult = FUN_1007fae7(slot, -1, 2);

                int ok = 0;
                if (seekResult == -1) {
                    int* dosErr = FUN_1007ab4a();
                    if (*dosErr == 0x83) ok = 1;
                } else {
                    param_3 &= 0x00FFFFFF;
                    int readResult = FUN_1008080a(slot, (void*)((char*)&param_3 + 3), 1);

                    if (readResult != 0 ||
                        ((param_3 >> 24) & 0xFF) != 0x1A ||
                        FUN_10086cfa(slot, seekResult) != -1) {
                        if (FUN_1007fae7(slot, 0, 0) != -1) ok = 1;
                    }
                }

                if (!ok) {
                    FUN_1007fcd8(slot);
                    result = 0xFFFFFFFF;
                } else {
                    result = slot;
                }
            } else {
                result = slot;
            }

            if (result == slot && tempStatus == 0 && (param_2 & 8)) {
                entry[0] |= 0x20;
            }
        } else {
            DAT_100d10e8(buffer);
        }
    }

    if (result == 0xFFFFFFFF) {
        uint err = DAT_100d1188();
        FUN_1007aace(err);
    }

    FUN_10085a20(slot);
    return result;
}
```

> Observação: os nomes de funções auxiliares e o significado exato de `param_1` (arquivo vs. contagem de samples) são inferências; o comportamento de seek/read é tratado como operação de arquivo/fluxo, pois a semântica exata não é confirmável apenas pelo decompilado.