# Relatório de tradução — `FUN_1002edfb`

## Nome provável
Construtor/inicializador de estrutura de objeto 3D/efeito (inferência), com base no padrão `__thiscall`, `memset` inicial e retorno de `this`.

## Assinatura provável
```c
void* __thiscall FUN_1002edfb(void* this, undefined4 param_2, int param_3)
```

## Parâmetros
- `this` (`param_1`): ponteiro para a estrutura a inicializar.
- `param_2`: valor armazenado no campo de offset `0x68`.
- `param_3`: seletor de tipo/modo; mapeado para valores internos `1`, `2` ou `3`.

## Passo a passo
1. Armazena `param_2` no campo de offset `0x68`.
2. Zera os primeiros `0x68` bytes da estrutura com `_memset`.
3. Define o campo de offset `0x00` conforme `param_3`:
   - `param_3 == 2` → `1`
   - `param_3 == 3` → `2`
   - caso contrário → `3`
4. Inicializa sete campos `float` consecutivos, offsets `0x04` a `0x1C`, com `1.0f`.
5. Calcula um valor via `FUN_10077514(_DAT_100d1608)` e armazena como `float` no offset `0x4C`.
6. Inicializa:
   - offset `0x60` com `0`;
   - offset `0x64` com `DAT_100fb0b8`;
   - offset `0x50` com `1.0f`;
   - offset `0x48` com `1.0f`.
7. Chama `FUN_1002eea8()`.
8. Retorna `this`.

## Globais e estrutura (offsets)
Estrutura mínima observada: pelo menos `0x6C` bytes (27 dwords).

| Offset | Tipo provável | Valor inicial | Observação |
|---|---:|---:|---|
| `0x00` | `int` | `1`, `2` ou `3` | Tipo/modo derivado de `param_3` |
| `0x04` | `float` | `1.0f` | |
| `0x08` | `float` | `1.0f` | |
| `0x0C` | `float` | `1.0f` | |
| `0x10` | `float` | `1.0f` | |
| `0x14` | `float` | `1.0f` | |
| `0x18` | `float` | `1.0f` | |
| `0x1C` | `float` | `1.0f` | |
| `0x48` | `float` | `1.0f` | |
| `0x4C` | `float` | resultado de `FUN_10077514` | |
| `0x50` | `float` | `1.0f` | |
| `0x60` | `int`/`float` | `0` | |
| `0x64` | valor opaco | `DAT_100fb0b8` | |
| `0x68` | `undefined4` | `param_2` | Armazenado antes do `memset` |

Globais usadas:
- `_DAT_100d1608`: argumento para `FUN_10077514`.
- `DAT_100fb0b8`: valor copiado para offset `0x64`.

## Chamadas importantes
- `_memset(param_1, 0, 0x68)`: zera a estrutura.
- `FUN_10077514(_DAT_100d1608)`: cálculo auxiliar; semântica exata não determinada pelo trecho (inferência).
- `FUN_1002eea8()`: chamada sem argumento explícito; pode depender de `this`/ECX conforme convenção de chamada (inferência).

## Pseudocódigo limpo
```c
void* __thiscall FUN_1002edfb(void* this, undefined4 param_2, int param_3)
{
    this->field_68 = param_2;

    memset(this, 0, 0x68);

    if (param_3 == 2) {
        this->type = 1;
    } else if (param_3 == 3) {
        this->type = 2;
    } else {
        this->type = 3;
    }

    this->f_04 = 1.0f;
    this->f_08 = 1.0f;
    this->f_0C = 1.0f;
    this->f_10 = 1.0f;
    this->f_14 = 1.0f;
    this->f_18 = 1.0f;
    this->f_1C = 1.0f;

    this->f_4C = (float)FUN_10077514(_DAT_100d1608);

    this->field_60 = 0;
    this->field_64 = DAT_100fb0b8;
    this->f_50 = 1.0f;
    this->f_48 = 1.0f;

    FUN_1002eea8();

    return this;
}
```