# Relatório de função decompilada

## Nome provável
`AtualizarEstadoMidia` / `UpdateMediaState` (inferência) — função de atualização/pump de estado de um objeto de mídia, animação ou stream.

## Assinatura provável
```c
uint32_t UpdateMediaState(int *obj);
```

## Parâmetros
- `param_1` / `obj`: ponteiro para o objeto principal (`int *`), tratado como estrutura com campos em offsets de 4 bytes.

## Visão geral
A função implementa uma pequena máquina de estados.  
- No estado `0xca`, inicializa o objeto via `FUN_100bc2fe`. Se um flag de prontidão estiver ativo, muda para `0xcf` e retorna `1`; caso contrário, muda para `0xcb`.  
- No estado `0xcb`, se o decodificador/produtor associado estiver ativo, executa um laço de processamento: chama o consumidor, depois o produtor/decodificador, e interpreta códigos de retorno (`0`, `1`, `2`, `3`).  
- Se o estado não for `0xca`, `0xcb` nem `0xcc`, dispara o tratador de erro virtual do objeto.  
- Ao final, chama `FUN_100b7d80` e propaga seu retorno.

## Passo a passo
1. Se `obj[5] == 0xca`:
   - Chama `FUN_100bc2fe(obj)` (inferência: inicialização/abertura).
   - Se o byte em `obj[0x10]` for diferente de zero:
     - Define `obj[5] = 0xcf`.
     - Retorna `1`.
   - Caso contrário, define `obj[5] = 0xcb`.
2. Se `obj[5] == 0xcb`:
   - Se o byte em `obj[100] + 0x10` for diferente de zero:
     - Entra em laço infinito:
       - Se `obj[2] != 0`, chama a primeira função virtual de `obj[2]`, passando `obj`.
       - Chama a primeira função virtual de `obj[100]`, passando `obj`; guarda o retorno em `status`.
       - Se `status == 0`: retorna `0` (inferência: falha/sem dados).
       - Se `status == 2`: sai do laço (inferência: fim/quebra do processamento).
       - Se `obj[2] != 0` e `status` for `1` ou `3`:
         - Incrementa o contador em `obj[2] + 0x04`.
         - Se `obj[2] + 0x08 <= obj[2] + 0x04`:
           - Adiciona `obj[0x47]` ao valor em `obj[2] + 0x08` (inferência: ajuste de limite de quadros/loop).
   - Define `obj[0x21] = obj[0x1f]`.
3. Senão, se `obj[5] != 0xcc`:
   - Preenche campos de erro em `*obj + 0x14` e `*obj + 0x18`.
   - Chama a primeira função virtual de `*obj`, passando `obj` (inferência: relatório de erro de estado inválido).
4. Chama `FUN_100b7d80(obj)` e retorna seu resultado.

## Estados observados
- `0xca` (`202`): inicialização (inferência).
- `0xcb` (`203`): processamento ativo (inferência).
- `0xcc` (`204`): estado aceito sem processamento adicional; provavelmente pausado/parado (inferência).
- `0xcf` (`207`): estado final/ pronto após inicialização bem-sucedida (inferência).

## Estruturas e offsets
Objeto principal `obj` (`int *`):

| Campo | Offset | Tipo lido | Uso |
|---|---:|---|---|
| `obj[0]` / `*obj` | `+0x00` | ponteiro | vtable/tratador virtual do objeto |
| `obj[2]` | `+0x08` | `int *` | consumidor/auxiliar com vtable e contadores (inferência) |
| `obj[5]` | `+0x14` | `int` | estado interno |
| `obj[0x10]` | `+0x40` | `char` | flag de prontidão/inicialização (inferência) |
| `obj[0x1f]` | `+0x7c` | `int` | valor copiado para `obj[0x21]` (inferência: posição/tempo atual) |
| `obj[0x21]` | `+0x84` | `int` | campo de saída/posição (inferência) |
| `obj[0x47]` | `+0x11c` | `int` | incremento de limite de quadros (inferência) |
| `obj[100]` | `+0x190` | `int *` | produtor/decodificador associado (inferência) |

Objeto auxiliar `obj[2]`:

| Campo | Offset | Tipo lido | Uso |
|---|---:|---|---|
| vtable | `+0x00` | ponteiro | método virtual 0 chamado com `obj` |
| contador atual | `+0x04` | `int` | incrementado em status `1` ou `3` |
| limite/quadros | `+0x08` | `int` | comparado e ajustado com `obj[0x47]` |

Objeto associado `obj[100]`:

| Campo | Offset | Tipo lido | Uso |
|---|---:|---|---|
| vtable | `+0x00` | ponteiro | método virtual 0 retorna status |
| flag ativo | `+0x10` | `char` | controla se o laço de processamento ocorre |

Tratador de erro virtual:

| Campo | Offset | Uso |
|---|---:|---|
| código de erro | `*obj + 0x14` | recebe `0x14` (`20`) |
| valor associado | `*obj + 0x18` | recebe o estado inválido |

## Chamadas importantes
- `FUN_100bc2fe(obj)`: inicialização/abertura do objeto (inferência).
- `FUN_100b7d80(obj)`: atualização/finalização complementar; seu retorno é propagado.
- Primeira função virtual de `obj[2]`: chamada antes de cada tentativa de processamento (inferência: preparação/consumo).
- Primeira função virtual de `obj[100]`: retorna status de processamento:
  - `0`: falha/sem dados, função retorna `0`.
  - `2`: encerra o laço.
  - `1` ou `3`: quadro processado, atualiza contadores.
- Primeira função virtual de `*obj`: tratador de erro virtual, chamado em estado inválido.

## Pseudocódigo limpo
```c
uint32_t UpdateMediaState(int *obj)
{
    if (obj[5] == 0xca) {
        FUN_100bc2fe(obj);

        if ((char)obj[0x10] != 0) {
            obj[5] = 0xcf;
            return 1;
        }

        obj[5] = 0xcb;
    }

    if (obj[5] == 0xcb) {
        if (*(char *)(obj[100] + 0x10) != 0) {
            while (1) {
                if (obj[2] != 0) {
                    ((void (*)(int *))*(void **)obj[2])(obj);
                }

                int status = ((int (*)(int *))*(void **)obj[100])(obj);

                if (status == 0) {
                    return 0;
                }
                if (status == 2) {
                    break;
                }

                if (obj[2] != 0 && (status == 3 || status == 1)) {
                    int *consumer = (int *)obj[2];

                    consumer[1]++; /* +0x04 */

                    if (consumer[2] <= consumer[1]) { /* +0x08 <= +0x04 */
                        consumer[2] += obj[0x47]; /* +0x11c */
                    }
                }
            }
        }

        obj[0x21] = obj[0x1f];
    }
    else if (obj[5] != 0xcc) {
        *(uint32_t *)(*(int *)obj + 0x14) = 0x14;
        *(int *)(*(int *)obj + 0x18) = obj[5];
        ((void (*)(int *))**(void ***)obj)(obj);
    }

    return FUN_100b7d80(obj);
}
```