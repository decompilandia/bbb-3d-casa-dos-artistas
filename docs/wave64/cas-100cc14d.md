# Relatório de função `FUN_100cc14d`

## Nome provável
`TestarBufferSomHardware` / `VerificarDispositivoSom` (inferência).

## Assinatura provável
```c
unsigned char FUN_100cc14d(void);
```
- Parâmetros: nenhum.
- Retorno: `unsigned char`/bool (`1` = condição considerada OK, `0` = falha ou mudança detectada).

## O que a função faz
1. Inicializa o resultado local como `1`.
2. Chama `FUN_100cbf92()` (função auxiliar desconhecida; inferência: preparação/reset do subsistema de áudio).
3. Preenche uma estrutura de 96 bytes (`0x60`) com zero e define o primeiro campo como `0x60`.
4. Consulta capacidades do dispositivo de som global `DAT_10138b80` via vtable `+0x10`, salvando o campo no offset `0x40` da estrutura em `iVar1`.
5. Tenta criar/alocar um buffer de som com `FUN_100c5c0b(0xfffffffe, 0x1000)` (inferência: criação de buffer; `-2` e `4096`).
6. Se a criação falhar, retorna `0`.
7. Se criar, configura vários campos do objeto buffer:
   - `+0x10c = 0x100` (256)
   - `+0x114 = 0x100` (256)
   - `+0x124 = 0x1032` (4146)
   - `+0x128 = 0xac44` (44100)
   - `+0x12c (300) = 0xff` (255)
   - `+0x130 = 0x80` (128)
   - `+0x134 = 0xff` (255)
8. Chama o método do buffer em vtable `+0x184`; se retornar falso/zero, retorna `0`.
9. Se inicializar com sucesso:
   - consulta novamente as capacidades do dispositivo;
   - se o campo offset `0x40` mudou em relação a `iVar1`, define resultado como `0`;
   - libera o buffer com `FUN_100c6028(iVar3)`;
   - retorna o resultado.

## Globais e estruturas

| Símbodo/offset | Interpretação provável |
|---|---|
| `DAT_10138b80` | Ponteiro global para dispositivo de som (inferência: `IDirectSound` ou equivalente). |
| vtable `*DAT_10138b80 + 0x10` | Método de consulta de capacidades (inferência: `GetCaps`). |
| `local_68[16]` + `local_28` | Estrutura de 96 bytes (`0x60`), provável `DSCAPS` (inferência). |
| `local_68[0] = 0x60` | Campo de tamanho da estrutura (`dwSize`). |
| offset `0x40` da estrutura (`local_28`) | Campo salvo antes/depois da criação do buffer; se a estrutura for `DSCAPS`, corresponde a `dwFreeHw3DStreamingBuffers` (inferência). |
| `iVar3 + 0x10c` | Campo do buffer/objeto de som, valor 256. |
| `iVar3 + 0x114` | Campo do buffer/objeto de som, valor 256. |
| `iVar3 + 0x124` | Campo do buffer/objeto de som, valor 4146. |
| `iVar3 + 0x128` | Campo do buffer/objeto de som, valor 44100 (provável taxa de amostragem). |
| `iVar3 + 0x12c` (`300`) | Campo do buffer/objeto de som, valor 255. |
| `iVar3 + 0x130` | Campo do buffer/objeto de som, valor 128. |
| `iVar3 + 0x134` | Campo do buffer/objeto de som, valor 255. |
| vtable `iVar3 + 0x184` | Método de inicialização do buffer (inferência: `Initialize`). |

## Chamadas importantes

| Chamada | Papel provável |
|---|---|
| `FUN_100cbf92()` | Preparação/reset auxiliar do áudio (inferência). |
| `memset(..., 0, 0x60)` | Zera estrutura de capacidades. |
| `(**(*DAT_10138b80 + 0x10))(...)` | Consulta capacidades do dispositivo de som. |
| `FUN_100c5c0b(0xfffffffe, 0x1000)` | Cria/aloca buffer de som (inferência). |
| `(**(iVar3 + 0x184))(iVar3)` | Inicializa o buffer criado (inferência). |
| `FUN_100c6028(iVar3)` | Libera/destrói o buffer (inferência). |

## Pseudocódigo limpo

```c
unsigned char TestarBufferSomHardware(void)
{
    unsigned char resultado = 1;
    DSCAPS caps;          // inferência: estrutura de 96 bytes
    int capsAntes;
    void *buffer;

    PrepararAudio();      // FUN_100cbf92, inferência

    memset(&caps, 0, 0x60);
    caps.dwSize = 0x60;   // inferência

    DispositivoSom_GetCaps(dispositivoSom, &caps); // vtable +0x10
    capsAntes = caps.campo_offset_0x40;            // inferência

    buffer = CriarBufferSom(0xfffffffe, 0x1000);  // FUN_100c5c0b
    if (buffer != NULL) {
        buffer->campo_0x10c = 0x100;
        buffer->campo_0x114 = 0x100;
        buffer->campo_0x124 = 0x1032;
        buffer->campo_0x128 = 0xac44;
        buffer->campo_0x12c = 0xff;
        buffer->campo_0x130 = 0x80;
        buffer->campo_0x134 = 0xff;

        if (buffer->Inicializar(buffer)) {          // vtable +0x184
            memset(&caps, 0, 0x60);
            caps.dwSize = 0x60;

            DispositivoSom_GetCaps(dispositivoSom, &caps);

            if (caps.campo_offset_0x40 != capsAntes) {
                resultado = 0;
            }

            LiberarBufferSom(buffer);              // FUN_100c6028
            return resultado;
        }
    }

    return 0;
}
```