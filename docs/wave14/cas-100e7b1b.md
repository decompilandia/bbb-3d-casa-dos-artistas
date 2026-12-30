# Relatório de análise — `FUN_100e7b1b`

## Nome provável (inferido)
`EAX_Init` / `InitEAXReverb` — inicializa suporte EAX/DirectSound 3D usando um sample interno nomeado `"FSOUND EAX Sample"`.

## Assinatura
```c
unsigned char FUN_100e7b1b(void); // sem parâmetros; retorna 1=sucesso, 0=falha (inferido)
```

## Objetivo (inferido)
Inicializar/reativar a interface EAX (`DAT_10138b9c`) a partir de um sample/alocação interna, configurar parâmetros de áudio e testar uma sequência de ambientes/presets EAX (`FUN_100e7ad8`). Retorna sucesso se a interface EAX for obtida e pelo menos um ambiente/preset for aceito.

## Passo a passo

1. Zera o retorno `uVar4 = 0`.
2. Se `DAT_10138b9c != NULL`, libera a interface anterior via `vtable[8]` (inferido: `Release`) e zera o ponteiro.
3. Trava o recurso global de áudio `DAT_1015b1c0` com `FUN_100cea24`.
4. Aloca/cria o objeto/sample interno:
   ```c
   DAT_10138b98 = FUN_100c5c0b(0xfffffffe, 0x5000);
   ```
5. Se a alocação for válida:
   1. Define o nome `"FSOUND EAX Sample"` via `FUN_100d1c44`.
   2. Preenche campos da estrutura do sample:
      - `+0x124 = 0x5031`
      - `+0x10C = 0x400` (1024)
      - `+0x114 = 0x400` (1024)
      - `+0x128 = 0xAC44` (44100)
      - `+0x12C` (offset decimal 300) `= 0xFF` (255)
      - `+0x130 = 0x80` (128)
      - `+0x134 = 0xFF` (255)
   3. Chama o método de preparação/abertura em `vtable[0x184 / 4]`.
   4. Obtém o ponteiro em `DAT_10138b98 + 0x168`.
   5. Se a preparação falhar ou esse ponteiro for `NULL`, libera o sample e aborta.
   6. Caso contrário, faz `QueryInterface`-like no ponteiro:
      ```c
      puVar1->vtable[0](puVar1, &DAT_101035d0, &local_8)
      ```
      - Se retornar `0` (S_OK, inferido), continua.
   7. Faz segunda consulta de interface:
      ```c
      local_8->vtable[0](local_8, &DAT_10103c10, &DAT_10138b9c)
      ```
      - Se falhar (`!= 0`), libera sample, zera ponteiros, libera `local_8` e aborta.
   8. Reseta `DAT_1013dc98 = 0`.
   9. Testa ambientes/presets EAX com `FUN_100e7ad8(0)` até `FUN_100e7ad8(24)`, interrompendo na primeira falha (curto-circuito `&&`).
   10. Se todos de `0` a `24` forem bem-sucedidos, chama também `FUN_100e7ad8(25)`.
   11. Se `DAT_1013dc98 != 0`:
       - Se o bit `0x20` estiver ativo, chama método `vtable[0x10 / 4]` da interface EAX:
         ```c
         DAT_10138b9c->vtable[4](DAT_10138b9c, &DAT_10103b28, 5, 0, 0, &local_c, 4)
         ```
         onde `local_c = 0xFFFFD8F0` (=-10000, inferido).
       - Define `uVar4 = 1`.
   12. Se `DAT_1013dc98 == 0`, faz limpeza:
       - libera `DAT_10138b9c` se não for `NULL`;
       - zera `DAT_10138b9c`;
       - libera `local_8`.
   13. Libera o sample `DAT_10138b98` e zera o ponteiro.
   14. Zera `DAT_10138b9c`.
6. Destrava o recurso de áudio com `FUN_100cea36`.
7. Retorna `uVar4`.

## Globais / estruturas (offsets)

| Símbodo | Tipo inferido | Descrição |
|---|---:|---|
| `DAT_10138b98` | `void*`/handle | Objeto/sample interno de áudio; liberado em falhas. |
| `DAT_10138b9c` | `int*`/COM interface | Interface EAX/DirectSound 3D; liberada por `vtable+8`. |
| `DAT_1015b1c0` | lock/mutex | Recurso travado por `FUN_100cea24`/`FUN_100cea36`. |
| `DAT_1013dc98` | `int`/flags | Máscara/estado de ambientes EAX (inferido: bits de suporte ou erros). |
| `DAT_101035d0` | GUID/constante | Primeiro GUID usado na consulta de interface. |
| `DAT_10103c10` | GUID/constante | Segundo GUID usado para obter interface EAX. |
| `DAT_10103b28` | GUID/constante | Parâmetro passado ao método final da interface EAX. |

### Offsets em `DAT_10138b98`

| Offset | Valor | Observação |
|---:|---:|---|
| `+0x10C` | `0x400` | Campo de configuração do sample (inferido: tamanho/buffer). |
| `+0x114` | `0x400` | Campo de configuração do sample. |
| `+0x124` | `0x5031` | Campo de configuração do sample. |
| `+0x128` | `0xAC44` | 44100 (inferido: sample rate). |
| `+0x12C` (decimal 300) | `0xFF` | 255. |
| `+0x130` | `0x80` | 128. |
| `+0x134` | `0xFF` | 255. |
| `+0x168` | ponteiro | Objeto base usado para `QueryInterface` (inferido). |
| `+0x184` | função | Método de preparação/abertura (inferido). |

### Variáveis locais

| Nome | Tipo | Uso |
|---|---:|---|
| `local_8` | `int*` | Interface intermediária obtida por consulta. |
| `local_c` | `int` | Valor `-10000` (`0xFFFFD8F0`) passado ao método final. |
| `uVar4` | `unsigned char` | Retorno de sucesso/falha. |

## Chamadas importantes

- `FUN_100cea24(DAT_1015b1c0)` — trava recurso global de áudio (inferido).
- `FUN_100c5c0b(0xfffffffe, 0x5000)` — aloca/cria sample interno.
- `FUN_100d1c44(DAT_10138b98, "FSOUND EAX Sample")` — nomeia o sample.
- `vtable[0x184/4]` — prepara/abre o sample.
- `vtable[0]` em `+0x168` e `local_8` — consultas de interface COM (inferido: `QueryInterface`).
- `FUN_100e7ad8(0..25)` — testa/configura ambientes EAX.
- `vtable[0x10/4]` em `DAT_10138b9c` — chamada final condicionada ao bit `0x20`.
- `FUN_100c6028(DAT_10138b98)` — libera o sample.
- `FUN_100cea36(DAT_1015b1c0)` — destrava recurso global.

## Pseudocódigo limpo

```c
unsigned char EAX_Init(void) // nome inferido
{
    unsigned char ok = 0;

    // Libera interface EAX anterior
    if (DAT_10138b9c != NULL) {
        DAT_10138b9c->Release(); // vtable+8, inferido
        DAT_10138b9c = NULL;
    }

    LockAudio(DAT_1015b1c0); // FUN_100cea24, inferido

    DAT_10138b98 = AllocSample(0xFFFFFFFE, 0x5000); // FUN_100c5c0b, inferido

    if (DAT_10138b98 != NULL) {
        SetSampleName(DAT_10138b98, "FSOUND EAX Sample"); // FUN_100d1c44

        DAT_10138b98->field_124 = 0x5031;
        DAT_10138b98->field_10C = 0x400;
        DAT_10138b98->field_114 = 0x400;
        DAT_10138b98->field_128 = 0xAC44; // 44100
        DAT_10138b98->field_12C = 0xFF;   // offset decimal 300
        DAT_10138b98->field_130 = 0x80;
        DAT_10138b98->field_134 = 0xFF;

        if (DAT_10138b98->Prepare() && // vtable+0x184, inferido
            DAT_10138b98->ptr_168 != NULL) {

            void *mid = NULL;
            int hr = DAT_10138b98->ptr_168->QueryInterface(&DAT_101035d0, &mid); // inferido

            if (hr == 0) { // S_OK
                hr = mid->QueryInterface(&DAT_10103c10, &DAT_10138b9c); // inferido

                if (hr != 0) {
                    FreeSample(DAT_10138b98);
                    DAT_10138b98 = NULL;
                    DAT_10138b9c = NULL;
                    mid->Release(); // vtable+8, inferido
                    goto unlock;
                }

                DAT_1013dc98 = 0;

                // Testa ambientes/presets EAX 0..24; para no primeiro erro
                if (TryEAXEnvironment(0) &&  // FUN_100e7ad8, inferido
                    TryEAXEnvironment(1) &&
                    TryEAXEnvironment(2) &&
                    TryEAXEnvironment(3) &&
                    TryEAXEnvironment(4) &&
                    TryEAXEnvironment(5) &&
                    TryEAXEnvironment(6) &&
                    TryEAXEnvironment(7) &&
                    TryEAXEnvironment(8) &&
                    TryEAXEnvironment(9) &&
                    TryEAXEnvironment(10) &&
                    TryEAXEnvironment(11) &&
                    TryEAXEnvironment(12) &&
                    TryEAXEnvironment(13) &&
                    TryEAXEnvironment(14) &&
                    TryEAXEnvironment(15) &&
                    TryEAXEnvironment(16) &&
                    TryEAXEnvironment(17) &&
                    TryEAXEnvironment(18) &&
                    TryEAXEnvironment(19) &&
                    TryEAXEnvironment(20) &&
                    TryEAXEnvironment(21) &&
                    TryEAXEnvironment(22) &&
                    TryEAXEnvironment(23) &&
                    TryEAXEnvironment(24)) {
                    TryEAXEnvironment(25);
                }

                if (DAT_1013dc98 != 0) {
                    if (DAT_1013dc98 & 0x20) {
                        int param = 0xFFFFD8F0; // -10000
                        DAT_10138b9c->Method_10(&DAT_10103b28, 5, 0, 0, &param, 4); // vtable+0x10
                    }
                    ok = 1;
                } else {
                    if (DAT_10138b9c != NULL) {
                        DAT_10138b9c->Release(); // vtable+8, inferido
                    }
                    DAT_10138b9c = NULL;
                    mid->Release(); // vtable+8, inferido
                }

                FreeSample(DAT_10138b98); // FUN_100c6028
                DAT_10138b98 = NULL;
                DAT_10138b9c = NULL;
            }
        } else {
            FreeSample(DAT_10138b98);
            DAT_10138b98 = NULL;
        }
    }

unlock:
    UnlockAudio(DAT_1015b1c0); // FUN_100cea36, inferido
    return ok;
}
```

## Observações de inferência

- Os nomes `Release`, `QueryInterface`, `LockAudio`, `UnlockAudio`, `AllocSample`, `FreeSample` e `TryEAXEnvironment` são inferidos pelo padrão de vtable e pelo contexto.
- `DAT_10138b9c` é tratado como interface COM; `vtable+8` é interpretado como `Release`.
- `DAT_1013dc98` é interpretado como máscara/estado de ambientes EAX, não como código de erro puro, porque o sucesso é associado a valor diferente de zero.
- O valor `0xFFFFD8F0` corresponde a `-10000`.