# Relatório de tradução — `FUN_100cc21e`

## Nome provável
`SetGraphicsMode` / `bbSetDisplayMode`  
*(inferência: configura/ativa um modo de vídeo a partir de um índice global e atualiza flags de estado do subsistema gráfico)*

## Assinatura provável
```c
void SetGraphicsMode(uint *statusFlags, int modeIndex);
```

## Parâmetros
- `statusFlags` (`uint *`): ponteiro para flags de saída/status. Bits observados: `1`, `2` e `0x10`.
- `modeIndex` (`int`): índice do modo na tabela global `DAT_10138980`, com stride de `0x10` bytes.

## Passo a passo
1. Chama `FUN_100cbf92()` — provável preparação/bloqueio do dispositivo ou da cena antes da troca de modo *(inferência)*.
2. Inicializa `ok = 1`.
3. Se `DAT_10138ba4` não for nulo, chama o callback com `&DAT_10138980[modeIndex]`, `&DAT_10138b80` e `0`; o resultado substitui `ok`.
4. Se `DAT_10138bac` não for nulo, chama outro callback com os mesmos argumentos; o resultado substitui `ok` novamente.
5. Se `ok != 0`, a alteração de modo é abortada.
6. Se `ok == 0`:
   - Se `*(g_Graphics + 0x18) == 0`:
     - obtém `uVar3 = FUN_10100310(2)`;
     - chama o método no offset `+0x18` da vtable de `DAT_10138b80`, passando `DAT_10138b80` e `uVar3`.
   - Caso contrário:
     - chama o mesmo método no offset `+0x18`, passando `DAT_10138b80`, `*(g_Graphics + 0x18)` e `2`.
   - *(inferência: criação/reset/definição do modo do dispositivo)*
7. Se o retorno dessa chamada for `0` (sucesso):
   - Zera uma estrutura local de `0x60` bytes.
   - Define o primeiro campo dessa estrutura como `0x60`, provavelmente seu tamanho *(inferência)*.
   - Chama o método no offset `+0x10` da vtable de `DAT_10138b80`, passando `DAT_10138b80` e o endereço da estrutura local.
   - Copia `local_24` para `*(g_Graphics + 0xADC)`.
   - Valida:
     - `local_38 != 0`;
     - `local_38 < 0x81`;
     - bit `0x20` de `local_60` está limpo.
   - Se `local_24 != 0`:
     - Define `*(uint *)g_Graphics = 1`.
     - Define `*statusFlags |= 1`.
     - Chama `FUN_100e7b1b()`:
       - Se retornar verdadeiro *(inferência: modo fullscreen ativo)*:
         - `*statusFlags |= 0x10`;
         - chama `FUN_100e7ea3()`.
       - Caso contrário:
         - chama `FUN_100e74f9()` *(inferência: testa visibilidade do cursor/pointer)*;
         - se retornar verdadeiro:
           - `*statusFlags |= 2`;
           - chama `FUN_100e77c3()`.
8. Chama `FUN_100cc618()` — provável finalização/destravamento após a operação *(inferência)*.
9. Retorna.

## Globais / estruturas / offsets

| Símbodo | Tipo provável | Uso |
|---|---|---|
| `DAT_10138980` | array de structs de `0x10` bytes | tabela de modos; acessada por `DAT_10138980 + modeIndex * 0x10` |
| `DAT_10138b80` | struct/objeto com vtable no primeiro campo | dispositivo/contexto gráfico global; passado por endereço |
| `DAT_10138ba4` | ponteiro de função callback ou `NULL` | callback prévio de validação/criação |
| `DAT_10138bac` | ponteiro de função callback ou `NULL` | callback posterior de validação/criação |
| `PTR_DAT_1011b8c4` (`g_Graphics`) | ponteiro para estrutura gráfica principal | estado e parâmetros do subsistema gráfico |
| `g_Graphics + 0x00` | `uint` | flag principal; recebe `1` em caso de sucesso |
| `g_Graphics + 0x18` | `int` | valor usado na criação/reset; `0` ativa caminho alternativo |
| `g_Graphics + 0xADC` | `int` | recebe `local_24` |
| `FUN_10100310` | função global | chamada com argumento `2`; retorno usado como parâmetro |
| `local_64` | struct local de `0x60` bytes | descritor/caps de modo; primeiro campo = tamanho |
| `local_60` | `byte` | campo em `local_64 + 0x04`; bit `0x20` é testado |
| `local_38` | `uint` | campo em `local_64 + 0x2C`; validado como `1..128` |
| `local_24` | `int` | campo em `local_64 + 0x40`; copiado para `g_Graphics + 0xADC` |

## Chamadas importantes
- `FUN_100cbf92()` — preparação antes da troca de modo *(inferência)*.
- `DAT_10138ba4(...)` — callback condicional.
- `DAT_10138bac(...)` — callback condicional.
- `FUN_10100310(2)` — obtém valor auxiliar.
- Método vtable `+0x18` de `DAT_10138b80` — provável criação/reset/definição de modo.
- Método vtable `+0x10` de `DAT_10138b80` — provável consulta de caps/descriptor do modo.
- `FUN_100e7b1b()` — teste provável de fullscreen *(inferência)*.
- `FUN_100e7ea3()` — ação associada a fullscreen *(inferência)*.
- `FUN_100e74f9()` — teste provável de visibilidade do cursor/pointer *(inferência)*.
- `FUN_100e77c3()` — ação associada ao cursor/pointer *(inferência)*.
- `FUN_100cc618()` — finalização após a operação *(inferência)*.

## Pseudocódigo limpo
```c
void SetGraphicsMode(uint *statusFlags, int modeIndex)
{
    int ok;
    int hr;
    uint uVar3;
    struct ModeDesc localDesc;   /* tamanho observado: 0x60 */
    /* localDesc.size = 0x60, etc. */

    FUN_100cbf92();

    ok = 1;

    if (DAT_10138ba4 != NULL) {
        ok = DAT_10138ba4(&displayModes[modeIndex], &g_DeviceObject, 0);
    }

    if (DAT_10138bac != NULL) {
        ok = DAT_10138bac(&displayModes[modeIndex], &g_DeviceObject, 0);
    }

    if (ok == 0) {
        if (g_Graphics->field_18 == 0) {
            uVar3 = FUN_10100310(2);
            hr = g_DeviceObject->Vtbl->Method_18(g_DeviceObject, uVar3);
        } else {
            hr = g_DeviceObject->Vtbl->Method_18(g_DeviceObject, g_Graphics->field_18, 2);
        }

        if (hr == 0) {
            memset(&localDesc, 0, 0x60);
            localDesc.size = 0x60;

            g_DeviceObject->Vtbl->Method_10(g_DeviceObject, &localDesc);

            g_Graphics->field_ADC = localDesc.field_40;

            if (localDesc.field_2C != 0 &&
                localDesc.field_2C < 0x81 &&
                (localDesc.flags_at_04 & 0x20) == 0) {

                if (localDesc.field_40 != 0) {
                    g_Graphics->flags = 1;
                    *statusFlags |= 1;

                    if (FUN_100e7b1b()) {                 /* inferência: fullscreen */
                        *statusFlags |= 0x10;
                        FUN_100e7ea3();
                    } else {
                        if (FUN_100e74f9()) {             /* inferência: cursor/pointer */
                            *statusFlags |= 2;
                            FUN_100e77c3();
                        }
                    }
                }
            }
        }
    }

    FUN_100cc618();
}
```