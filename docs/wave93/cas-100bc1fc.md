# Relatório de Tradução — FUN_100bc1fc

## Nome provável (inferência)
`PrepararFormatoSuperficie` / `ConfigurarCanaisImagem` — rotina de inicialização/validação de formato de uma superfície de imagem/texture (Blitz3D), que deriva bytes-por-pixel/canais a partir de um seletor de formato e ajusta flags de uso.

## Parâmetros
- `param_1` (`int *`): ponteiro para estrutura de superfície/imagem (array de inteiros). Campos relevantes listados abaixo.

## Passo a passo
1. **Validação de tipo**: se `param_1[5]` (offset `0x14`) != `0xca` (202), reporta erro via objeto apontado por `*param_1`: escreve `0x14` em `+0x14` e o valor de `param_1[5]` em `+0x18`, então invoca a função virtual em `*param_1` (vtable[0]) passando `param_1`.
2. **Cópia de dimensões/parâmetros**: `param_1[0x17] = param_1[7]` e `param_1[0x18] = param_1[8]`.
3. **Derivação de canais/bytes** a partir de `param_1[0xb]` (offset `0x2c`):
   - `== 1` → `param_1[0x19] = 1`
   - `> 1` e `< 4` (2 ou 3) → `param_1[0x19] = 3`
   - `>= 4` e `< 6` (4 ou 5) → `param_1[0x19] = 4`
   - caso contrário (0 ou ≥ 6) → `param_1[0x19] = param_1[9]`
4. **Flag de uso** (byte em offset `0x4a`): se for `'\0'`, `iVar3 = param_1[0x19]`; senão `iVar3` permanece `1`. Resultado em `param_1[0x1a]`.
5. **Verificação auxiliar**: chama `FUN_100bc289(param_1)`. Se retorna `'\0'`, `param_1[0x1b] = 1`; senão `param_1[0x1b] = param_1[0x45]`.

## Globais / Estrutura (offsets)
Campos de `param_1` (índice × 4):
- `[0]` (`0x00`): ponteiro para objeto de erro/logger (vtable).
- `[5]` (`0x14`): tipo/formato esperado (comparado com `0xca`).
- `[7]` (`0x1c`): origem copiada para `[0x17]`.
- `[8]` (`0x20`): origem copiada para `[0x18]`.
- `[9]` (`0x24`): valor padrão para `[0x19]`.
- `[0xb]` (`0x2c`): seletor de formato (mapeia para canais/bytes).
- `[0x17]` (`0x5c`): destino da cópia de `[7]`.
- `[0x18]` (`0x60`): destino da cópia de `[8]`.
- `[0x19]` (`0x64`): canais/bytes calculados.
- `[0x1a]` (`0x68`): resultado final (iVar3).
- `[0x1b]` (`0x6c`): resultado da verificação `FUN_100bc289`.
- `[0x45]` (`0x114`): valor alternativo usado quando a verificação retorna não-zero.
- byte em `+0x4a` (`74`): flag de uso (inferência: "usar valor calculado vs. 1").

Objeto apontado por `*param_1`:
- `+0x14` (`20`): código de erro (`0x14`).
- `+0x18` (`24`): valor de `param_1[5]`.

## Chamadas importantes
- `FUN_100bc289(param_1)` — verificação auxiliar (inferência: suporte a formato/hardware); retorno `char`.
- Chamada virtual `(**(code **)*param_1)(param_1)` — handler de erro/validação.

## Pseudocódigo limpo
```c
void PrepararFormatoSuperficie(Superficie *s) {
    // Validação de tipo
    if (s->tipo != 0xca) {
        s->logger->codigoErro = 0x14;
        s->logger->valor     = s->tipo;
        s->logger->handler(s);
    }

    s->campo_0x5c = s->campo_0x1c;
    s->campo_0x60 = s->campo_0x20;

    int seletor = s->campo_0x2c;
    int canais  = 1;

    if (seletor == 1) {
        s->campo_0x64 = 1;
    } else if (seletor > 1) {
        if (seletor < 4) {
            s->campo_0x64 = 3;
        } else if (seletor < 6) {
            s->campo_0x64 = 4;
        } else {
            s->campo_0x64 = s->campo_0x24;
        }
    } else {
        s->campo_0x64 = s->campo_0x24;
    }

    if (s->flag_0x4a == 0) {
        canais = s->campo_0x64;
    }
    s->campo_0x68 = canais;

    if (FUN_100bc289(s) == 0) {
        s->campo_0x6c = 1;
    } else {
        s->campo_0x6c = s->campo_0x114;
    }
}
```