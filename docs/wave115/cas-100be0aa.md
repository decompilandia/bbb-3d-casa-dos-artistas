# Relatório de tradução — `FUN_100be0aa`

## Nome provável
`ProcessarBlocoDeStream` / `AtualizarStreamEmChunks` *(inferência)* — rotina que inicializa, quando necessário, um estado de stream e processa um bloco de dados, reiniciando o estado ao atingir o limite configurado.

## Assinatura provável
```c
void ProcessarBlocoDeStream(void *objeto, uint32_t param_2, uint32_t param_3, uint32_t param_4);
```
Os três últimos parâmetros são valores opacos de 4 bytes no decompilado; podem ser ponteiros, buffers ou parâmetros de decodificação *(inferência)*.

## Passo a passo
1. Obtém o ponteiro de estado de stream em `objeto + 0x184`.
2. Se o flag de ativo/inicializado em `estado + 0x30` for zero:
   - chama o método de inicialização indireto localizado em `*(objeto + 0x188) + 0x0C`, passando `objeto` e `estado + 0x08`;
   - se retornar `0`, encerra sem alterar o estado;
   - caso contrário, marca `estado + 0x30 = 1`.
3. Lê o tamanho/limite do bloco em `objeto + 0x118`.
4. Obtém o endereço do contador/progresso em `estado + 0x34`.
5. Chama o método de processamento indireto localizado em `*(objeto + 0x18C) + 0x04`, passando:
   - `objeto`;
   - `estado + 0x08`;
   - endereço do contador em `estado + 0x34`;
   - tamanho/limite do bloco;
   - `param_2`, `param_3`, `param_4`.
6. Se o contador for maior ou igual ao tamanho/limite:
   - desativa o estado (`estado + 0x30 = 0`);
   - zera o contador (`estado + 0x34 = 0`).

## Estruturas e offsets observados

### Objeto principal (`param_1`)
| Offset | Tipo | Uso |
|---:|---|---|
| `+0x118` | `uint32_t` | Tamanho/limite do bloco processado (`uVar3`) |
| `+0x184` | ponteiro | Ponteiro para o estado de stream (`iVar2`) |
| `+0x188` | ponteiro | Tabela/objeto com método de inicialização em `+0x0C` |
| `+0x18C` | ponteiro | Tabela/objeto com método de processamento em `+0x04` |

### Estado de stream (`iVar2`)
| Offset | Tipo | Uso |
|---:|---|---|
| `+0x08` | ponteiro/área | Buffer/estrutura passada aos métodos indiretos |
| `+0x30` | `char` | Flag de ativo/inicializado |
| `+0x34` | `uint32_t` | Contador/progresso atualizado pelo método de processamento |

## Chamadas importantes
1. **Inicialização indireta**
   ```c
   int ok = (*( (int (**)(void *, void *))(*(void **)(obj + 0x188)) + 3 ))(obj, estado + 8);
   ```
   Offset do ponteiro de função: `*(obj + 0x188) + 0x0C`.

2. **Processamento indireto**
   ```c
   (*( (void (**)(void *, void *, uint32_t *, uint32_t, uint32_t, uint32_t, uint32_t))(*(void **)(obj + 0x18C)) + 1 ))(
       obj, estado + 8, &estado->progresso, tamanhoBloco, param_2, param_3, param_4);
   ```
   Offset do ponteiro de função: `*(obj + 0x18C) + 0x04`.

## Pseudocódigo limpo
```c
void ProcessarBlocoDeStream(void *obj, uint32_t param_2, uint32_t param_3, uint32_t param_4)
{
    StreamState *st = *(StreamState **)((char *)obj + 0x184);

    if (st->ativo == 0) {
        void **tabelaInit = *(void ***)((char *)obj + 0x188);
        int (*inicializar)(void *, void *) = (int (*)(void *, void *))tabelaInit[3]; /* +0x0C */

        int ok = inicializar(obj, (char *)st + 0x08);
        if (ok == 0) {
            return;
        }

        st->ativo = 1;
    }

    uint32_t tamanhoBloco = *(uint32_t *)((char *)obj + 0x118);
    uint32_t *progresso = (uint32_t *)((char *)st + 0x34);

    void **tabelaProcesso = *(void ***)((char *)obj + 0x18C);
    void (*processar)(void *, void *, uint32_t *, uint32_t, uint32_t, uint32_t, uint32_t) =
        (void (*)(void *, void *, uint32_t *, uint32_t, uint32_t, uint32_t, uint32_t))tabelaProcesso[1]; /* +0x04 */

    processar(obj, (char *)st + 0x08, progresso, tamanhoBloco, param_2, param_3, param_4);

    if (tamanhoBloco <= *progresso) {
        st->ativo = 0;
        *progresso = 0;
    }
}
```