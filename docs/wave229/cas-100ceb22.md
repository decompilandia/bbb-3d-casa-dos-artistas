# Relatório de função decompilada

## Nome provável
`FUN_100ceb22` — inicializador/assegurador de recurso ou buffer de `0x4000` bytes associado a `DAT_100ceb70` (inferência).

## Assinatura
```c
uint FUN_100ceb22(void);
```
- Parâmetros: nenhum.
- Retorno: `uint`, com byte baixo usado como status/codificação (inferência).

## Passo a passo
1. Lê o campo `+0x1560` da estrutura apontada por `PTR_DAT_1011b8c4`.
2. Se esse campo for `0`, considera que o recurso ainda não foi inicializado.
3. Chama `FUN_100ce97b(&DAT_100ceb70, 0, 0, 0x4000)`, provavelmente para criar/alocar/inicializar um recurso/buffer de tamanho `0x4000`.
4. Armazena o resultado no campo `+0x1560`.
5. Se o resultado continuar `0`, marca falha em `DAT_101337d8 = 0xC` e retorna o ponteiro global com byte baixo `0`.
6. Se o campo já estiver inicializado ou a inicialização tiver sucesso, retorna o ponteiro global com byte baixo `1`.

## Globais e estruturas
| Símbodo | Tipo inferido | Uso |
|---|---|---|
| `PTR_DAT_1011b8c4` | ponteiro para estrutura global de estado | base da estrutura acessada |
| `PTR_DAT_1011b8c4 + 0x1560` | `int`/ponteiro de 4 bytes | campo de recurso/buffer inicializado; `0` significa não inicializado/falha |
| `DAT_101337d8` | inteiro global | código de erro/status; recebe `0xC` em falha |
| `DAT_100ceb70` | dado/endereço passado a `FUN_100ce97b` | argumento provável de nome/caminho/configuração (inferência) |

## Chamadas importantes
- `FUN_100ce97b(&DAT_100ceb70, 0, 0, 0x4000)` — criação/alocação/inicialização de recurso com tamanho `0x4000` (inferência).

## Pseudocódigo limpo
```c
uint FUN_100ceb22(void)
{
    if (g_state->field_0x1560 == 0) {
        g_state->field_0x1560 = FUN_100ce97b(&DAT_100ceb70, 0, 0, 0x4000);

        if (g_state->field_0x1560 == 0) {
            g_errorCode = 0xC;
            return (uint)g_state & 0xFFFFFF00; // byte baixo = 0
        }
    }

    return ((uint)g_state & 0xFFFFFF00) | 1; // byte baixo = 1
}
```