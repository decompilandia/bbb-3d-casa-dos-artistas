# Relatório de tradução — `FUN_1005dbc0`

## Nome provável
`Vector8::insert` / inserção em contêiner de elementos de 8 bytes (inferência).  
A função se comporta como `insert(pos, value)` de um vetor dinâmico, com realocação quando não há capacidade livre.

## Parâmetros
- `param_1` (`this`): ponteiro para o contêiner.
- `param_2`: ponteiro/iterador para a posição de inserção (`Elem* pos`).
- `param_3`: ponteiro para o valor a inserir (`const Elem* value`).

## Retorno
- Ponteiro para o elemento recém-inserido no buffer atual (inferência).

## Estrutura do contêiner (offsets)
- `this + 0x04`: `begin` — início do buffer.
- `this + 0x08`: `end` — fim lógico (um após o último elemento).
- `this + 0x0C`: `capacityEnd` — fim da capacidade alocada.
- Elemento: 8 bytes = dois `undefined4` (dois campos de 4 bytes).

## Passo a passo
1. Lê `begin`, `end` e calcula o índice de inserção: `(pos - begin) / 8`.
2. Se não há capacidade livre (`capacityEnd == end`):
   - Calcula crescimento: `1` se buffer vazio ou tamanho `< 2`, senão tamanho atual.
   - Nova capacidade = tamanho antigo + crescimento.
   - Aloca novo buffer com `operator_new`.
   - Copia elementos anteriores a `pos`.
   - Copia `value` na posição de inserção.
   - Copia o sufixo antigo `[pos, end)` para após o valor inserido.
   - Destrói e libera o buffer antigo.
   - Atualiza `begin`, `end` e `capacityEnd`.
   - Retorna ponteiro para o elemento inserido no novo buffer.
3. Se há capacidade livre:
   - Se `pos == end`: constrói/preenche o novo elemento no fim.
   - Caso contrário: desloca elementos para a direita e escreve `value` em `pos`.
   - Incrementa `end`.
   - Retorna `begin + índice`.

## Chamadas importantes
- `operator_new`: alocação do novo buffer.
- `FUN_10064380`: cópia/construção de elemento de 8 bytes (inferência).
- `FUN_1005e6b0`: cópia/movimentação de intervalo de elementos (inferência).
- `FUN_1005e6f0`: preenchimento/construção com valor (inferência).
- `FUN_10036d90`: destruição do intervalo antigo (inferência).
- `FUN_10069565`: liberação do buffer antigo (inferência).
- `FUN_1005e690`: provavelmente retorna a contagem antiga de elementos (inferência).

## Pseudocódigo limpo

```c
void* insert(Container* self, Elem* pos, const Elem* value)
{
    Elem* begin = self->begin;
    Elem* end   = self->end;
    size_t idx  = (pos - begin); // em unidades de 8 bytes

    // Sem capacidade livre: realoca
    if (self->capacityEnd == end) {
        size_t oldSize = (end - begin);
        size_t growth  = (begin == NULL || oldSize < 2) ? 1 : oldSize;
        size_t newCap  = oldSize + growth;

        Elem* newBuf = (Elem*)operator_new(newCap * sizeof(Elem));

        Elem* dst = newBuf;
        for (Elem* p = begin; p != pos; ++p, ++dst)
            copyElem(dst, p);          // FUN_10064380

        copyElem(dst++, value);        // insere valor

        copyRange(pos, end, dst);     // FUN_1005e6b0

        destroyRange(begin, end);      // FUN_10036d90
        freeBuffer(begin);            // FUN_10069565

        self->capacityEnd = newBuf + newCap;

        size_t oldSize2 = FUN_1005e690(); // inferência: contagem antiga
        self->begin = newBuf;
        self->end   = newBuf + oldSize2 + 1;

        return self->begin + idx;
    }

    // Há capacidade livre
    if (pos == end) {
        // inserção no fim
        copyRange(pos, end, pos + 1); // intervalo vazio na prática
        fillConstruct(end, 1, value);  // FUN_1005e6f0
    } else {
        // desloca elementos para a direita
        copyElem(end, end - 1);       // FUN_1005e6b0(end-8, end, end)

        Elem* dst = end;
        Elem* src = end;
        while (pos != src - 1) {      // desloca [pos, end-1) -> [pos+1, end)
            dst[-2] = src[-4];
            dst[-1] = src[-3];
            dst -= 2;
            src -= 2;
        }

        // escreve o valor em pos
        if (pos != pos + 1) {         // executa uma vez
            pos[0] = value[0];
            pos[1] = value[1];
            pos += 2;
        }
    }

    self->end += 1; // +8 bytes
    return self->begin + idx;
}
```