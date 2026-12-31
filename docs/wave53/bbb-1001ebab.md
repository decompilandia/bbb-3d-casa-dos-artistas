# Relatório de tradução — `FUN_1001ebab`

## Nome provável
`Clone/Copy` de um objeto do runtime (inferência): aloca um novo objeto e copia campos selecionados de um objeto de origem. Pode ser algo como `CopyEntity`/`CopyMesh`/`CloneObject`, mas o nome exato não pode ser determinado apenas pelo decompilado.

## Assinatura provável
```c
Objeto* FUN_1001ebab(Objeto* src /*, byte flag? */);
```
- Retorno: ponteiro para o novo objeto (`undefined4 *`).
- `src`: ponteiro para objeto de origem, lido em `EBP+8`.
- Existe um byte de flag lido em `EBP+0xb`; sua origem exata é ambígua no decompilado (inferência: pode ser byte alto do primeiro argumento de pilha ou parâmetro adjacente não recuperado corretamente).

## Passo a passo
1. Chama `FUN_1007622c()` para alocar/inicializar o novo objeto; o ponteiro resultante fica em `ECX` (`extraout_ECX`).
2. Salva o ponteiro do novo objeto em variável local.
3. Copia o byte de flag para o campo no offset `+0x10` do novo objeto.
4. Entra em escopo de tratamento de exceções com `FUN_10001fd7(0)`.
5. Lê o objeto de origem (`src = *(EBP+8)`).
6. Copia quatro dwords da origem para o novo objeto:
   - `src+0x08` → `novo+0x00`
   - `src+0x0C` → `novo+0x04`
   - `src+0x10` → `novo+0x08`
   - `src+0x14` → `novo+0x0C`
7. Obtém a string da origem em `src+0x30`.
8. Copia o byte de flag para uma estrutura local em `EBP-0x20`.
9. Calcula `strlen(string_origem)`.
10. Chama `FUN_10002204(string_origem, tamanho)` (inferência: copia/aloca dados da string).
11. Lê o global `DAT_100d1420`.
12. Marca estado de exceção local como `1`.
13. Chama `FUN_10001e5b(EBP-0x20, 0, DAT_100d1420)` (inferência: constrói objeto/auxiliar de string).
14. Restaura estado de exceção local para `0`.
15. Sai do escopo com `FUN_10001fd7(1)`.
16. Rele a origem e copia mais quatro dwords:
   - `src+0x28` → `novo+0x20`
   - `src+0x2C` → `novo+0x24`
   - `src+0x40` → `novo+0x28`
   - `src+0x44` → `novo+0x2C`
17. Restaura `ExceptionList`.
18. Retorna o ponteiro do novo objeto.

## Globais e estruturas (offsets)
### Objeto de origem/destino
| Offset | Tipo provável | Uso |
|---|---:|---|
| `+0x00` | dword | copiado de `src+0x08` |
| `+0x04` | dword | copiado de `src+0x0C` |
| `+0x08` | dword | copiado de `src+0x10` |
| `+0x0C` | dword | copiado de `src+0x14` |
| `+0x10` | byte | flag de construção |
| `+0x20` | dword | copiado de `src+0x28` |
| `+0x24` | dword | copiado de `src+0x2C` |
| `+0x28` | dword | copiado de `src+0x40` |
| `+0x2C` | dword | copiado de `src+0x44` |
| `+0x30` | ponteiro char* | string/nome da origem |

### Variáveis locais
| Local | Uso |
|---|---|
| `EBP-0x10` | ponteiro para o novo objeto |
| `EBP-0x20` | estrutura temporária inicializada com o byte de flag |
| `EBP-0x04` | estado/escopo de exceção |
| `EBP-0x0C` | `ExceptionList` salvo |

### Global
| Símbolo | Uso provável |
|---|---|
| `DAT_100d1420` | valor padrão/global passado para `FUN_10001e5b` (inferência: string vazia, alocador ou configuração padrão) |

## Chamadas importantes
| Função | Papel provável |
|---|---|
| `FUN_1007622c()` | aloca/inicializa o novo objeto; retorna ponteiro em `ECX` (inferência) |
| `FUN_10001fd7(0/1)` | entrada/saída de escopo de exceções (inferência) |
| `_strlen` | calcula tamanho da string da origem |
| `FUN_10002204(str, len)` | copia/processa dados da string (inferência) |
| `FUN_10001e5b(local, 0, DAT_100d1420)` | constrói objeto/auxiliar temporário (inferência) |

## Pseudocódigo limpo
```c
Objeto* FUN_1001ebab(Objeto* src /*, byte flag? */)
{
    Objeto* obj = FUN_1007622c();          // novo objeto
    obj->flag_10 = flag;                  // byte em +0x10

    FUN_10001fd7(0);                      // escopo de exceção

    obj->f00 = src->f08;
    obj->f04 = src->f0C;
    obj->f08 = src->f10;
    obj->f0C = src->f14;

    char* s = src->f30;                   // string da origem
    Temp t;
    t.flag = flag;

    size_t len = strlen(s);
    FUN_10002204(s, len);

    void* g = DAT_100d1420;
    estado_excecao = 1;
    FUN_10001e5b(&t, 0, g);
    estado_excecao = 0;

    FUN_10001fd7(1);

    obj->f20 = src->f28;
    obj->f24 = src->f2C;
    obj->f28 = src->f40;
    obj->f2C = src->f44;

    return obj;
}
```