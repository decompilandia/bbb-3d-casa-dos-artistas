# Relatório de Função Decompilada

## Nome provável
`CreateTextureFromBuffer` / `SetTextureData` (inferência) — cria/associa uma textura (ou superfície) a partir de um buffer de pixels e um nome, registrando-a no contexto `param_1`.

## Assinatura
```c
void FUN_100c4ac7(
    void* ctx,          // param_1: contexto/allocator (inferência)
    void* obj,          // param_2: objeto textura/superfície (inferência)
    char* name,         // param_3: nome/identificador (string)
    unsigned char flag, // param_4: byte de configuração (inferência: formato/flags)
    void* data,         // param_5: buffer de dados (pixels)
    size_t size         // param_6: tamanho do buffer
);
```

## Parâmetros
| Parâmetro | Tipo | Descrição (inferência) |
|-----------|------|------------------------|
| `param_1` | `int`/ponteiro | Contexto ou alocador de memória (passado a todas as alocações). |
| `param_2` | `int`/ponteiro | Objeto alvo (textura/superfície) que receberá os dados. |
| `param_3` | `char*` | Nome/identificador da textura (string C). |
| `param_4` | `undefined1` | Byte de configuração (formato ou flag). |
| `param_5` | `int`/ponteiro | Buffer de dados (pixels) a ser copiado. |
| `param_6` | `undefined4` | Tamanho em bytes do buffer `param_5`. |

## Passo a passo
1. Valida que `param_1`, `param_2`, `param_3` e `param_5` são não-nulos; caso contrário, retorna sem fazer nada.
2. Calcula `strlen(param_3)`.
3. Aloca `strlen(param_3) + 1` bytes em `param_1` → `uVar2` (buffer para o nome).
4. Copia `param_3` para `uVar2` (inferência: `strcpy`).
5. Aloca `param_6` bytes em `param_1` → `uVar3` (buffer para os dados).
6. Copia `param_5` → `uVar3` com tamanho `param_6` (inferência: `memcpy`).
7. Chama `FUN_100bcfc0(param_1, param_2, 0x10, 0)` — provável registro/associação do objeto no contexto (inferência).
8. Seta flags no objeto `param_2`:
   - `param_2 + 0xb8` (uint): OR com `0x10`.
   - `param_2 + 0x09` (byte): OR com `0x10`.
9. Armazena ponteiros/tamanho no objeto:
   - `param_2 + 0xc8` (200): `uVar3` (buffer de dados).
   - `param_2 + 0xc4`: `uVar2` (buffer do nome).
   - `param_2 + 0xcc`: `param_6` (tamanho dos dados).
   - `param_2 + 0xd0`: `param_4` (byte de configuração).

## Globais / Estruturas (offsets em `param_2`)
| Offset | Tipo | Uso (inferência) |
|--------|------|------------------|
| `+0x09` | `byte` | Flags de estado (bit 0x10 setado). |
| `+0xb8` | `uint` | Flags (bit 0x10 setado). |
| `+0xc4` | `void*` | Ponteiro para cópia do nome (`uVar2`). |
| `+0xc8` (200) | `void*` | Ponteiro para cópia dos dados (`uVar3`). |
| `+0xcc` | `size_t`/`uint` | Tamanho do buffer de dados. |
| `+0xd0` | `byte` | Configuração/formato (`param_4`). |

## Chamadas importantes
| Função | Papel (inferência) |
|--------|---------------------|
| `_strlen` | `strlen` padrão. |
| `FUN_100b8d4f(ctx, size)` | Alocador de memória no contexto `ctx` (inferência: `malloc`/`alloc`). |
| `FUN_10076d50(dst, src)` | Cópia de string (inferência: `strcpy`). |
| `FUN_10076400(dst, src, size)` | Cópia de memória (inferência: `memcpy`). |
| `FUN_100bcfc0(ctx, obj, 0x10, 0)` | Registro/associação do objeto no contexto (inferência). |

## Pseudocódigo limpo
```c
void CreateTextureFromBuffer(void* ctx, void* obj, const char* name,
                            unsigned char cfg, const void* data, size_t size)
{
    if (!ctx || !obj || !name || !data) return;

    size_t nameLen = strlen(name);
    char* nameCopy = (char*)Alloc(ctx, nameLen + 1);
    strcpy(nameCopy, name);

    void* dataCopy = Alloc(ctx, size);
    memcpy(dataCopy, data, size);

    Register(ctx, obj, 0x10, 0);

    ((uint*)obj)[0xb8 / 4] |= 0x10;   // obj->flags |= 0x10
    ((unsigned char*)obj)[9] |= 0x10;  // obj->state |= 0x10

    *(void**)((char*)obj + 0xc8) = dataCopy;   // dados
    *(void**)((char*)obj + 0xc4) = nameCopy;   // nome
    *(size_t*)((char*)obj + 0xcc) = size;      // tamanho
    *(unsigned char*)((char*)obj + 0xd0) = cfg; // config
}
```