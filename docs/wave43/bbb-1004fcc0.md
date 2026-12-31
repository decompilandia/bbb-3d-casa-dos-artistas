# Relatório da função `thunk_FUN_10046970`

## Nome provável
**Destrutor (ou thunk de destrutor) de uma classe C++** cuja vtable é `PTR_FUN_100d1738`.  
Inferência: a função começa atribuindo a vtable ao objeto (`*param_1 = &PTR_FUN_100d1738`) e depois libera recursos internos, padrão típico de destrutor.

## Parâmetros
- `param_1` (`undefined4 *` / `this`): ponteiro para a instância do objeto.  
  Inferência: é um ponteiro `this` passado em registrador (`__fastcall`).

## Visão geral do fluxo
1. Instala tratamento de exceção (SEH) padrão do compilador.
2. Define a vtable do objeto para `PTR_FUN_100d1738`.
3. Libera um subobjeto/ponteiro armazenado em `param_1[0x8b]` (offset `0x22c`), se existir.
4. Zera um conjunto de campos interpretados como vetor/estrutura em `param_1 + 0x47` (offsets `0x11c`, `0x120`, `0x124`).
5. Percorre um vetor de ponteiros em `param_1[0x4b]` (offset `0x12c`), com fim em `param_1[0x4c]` (offset `0x130`).
6. Para cada elemento não nulo:
   - chama método virtual no slot de offset `0x1c`;
   - se retornar verdadeiro, move/registra o elemento em outro vetor via `FUN_100449f0(param_1 + 0x47)` e chama método virtual no slot de offset `0x18`;
   - se retornar falso, zera a entrada do vetor.
7. Ao terminar a iteração, libera o vetor principal, outro bloco em `param_1[0x3a]` (offset `0xe8`) e chama limpeza final.
8. Restaura a lista de exceção e retorna.

## Globais / estruturas e offsets observados

| Expressão no código | Offset decimal | Offset hex | Interpretação provável |
|---|---:|---:|---|
| `*param_1` | 0 | `0x00` | vtable do objeto |
| `param_1[0x3a]` | 232 | `0xe8` | ponteiro/base de estrutura ou vetor auxiliar |
| `param_1[0x3b]` | 236 | `0xec` | campo associado ao anterior |
| `param_1[0x3c]` | 240 | `0xf0` | campo associado ao anterior |
| `param_1[0x47]` | 284 | `0x11c` | início de vetor/estrutura A |
| `param_1[0x48]` | 288 | `0x120` | fim/tamanho/capacidade de A |
| `param_1[0x49]` | 292 | `0x124` | fim/tamanho/capacidade de A |
| `param_1[0x4b]` | 300 | `0x12c` | início de vetor de ponteiros B |
| `param_1[0x4c]` | 304 | `0x130` | fim de vetor B |
| `param_1[0x4d]` | 308 | `0x134` | capacidade de vetor B |
| `param_1[0x8b]` | 556 | `0x22c` | ponteiro para subobjeto/buffer |

Campos do subobjeto em `iVar1`:

| Campo | Offset | Uso |
|---|---:|---|
| `*(iVar1 + 0x24)` | `0x24` | ponteiro/dados passado para `FUN_10036d90` e liberado por `FUN_10069565` |
| `*(iVar1 + 0x28)` | `0x28` | tamanho/quantidade passado para `FUN_10036d90` |
| `*(iVar1 + 0x2c)` | `0x2c` | campo zerado |

## Chamadas importantes

| Chamada | Uso observado | Papel provável |
|---|---|---|
| `FUN_10036d90(ptr, size)` | chamada com `*(iVar1+0x24)` e `*(iVar1+0x28)` | liberação/desinicialização de bloco de dados |
| `FUN_10069565(ptr)` | libera ponteiros | `delete`/`free` de memória |
| `FUN_10047aa0()` | chamada sem argumentos visíveis | limpeza auxiliar do subobjeto |
| `FUN_10064560()` | chamada sem argumentos visíveis | limpeza auxiliar/global |
| `FUN_100449f0(param_1 + 0x47)` | retorna ponteiro usado como `+0x24` | inserção/alocação em vetor A |
| método virtual `+0x1c` | retorna `char` | teste/condição do objeto |
| método virtual `+0x18` | recebe ponteiro | transferência/configuração do objeto |
| `FUN_10054050()` | chamada antes da liberação do vetor B | destruição auxiliar do vetor B |
| `FUN_100446a0()` | chamada final | destrutor base ou limpeza final |

## Pseudocódigo limpo

```c
void __fastcall Classe::destrutor(this)
{
    this->vtable = &PTR_FUN_100d1738;

    // Libera subobjeto em this[0x8b] (offset 0x22c), se existir.
    if (this->obj_0x22c != NULL) {
        p = this->obj_0x22c;

        FUN_10036d90(p->data_0x24, p->size_0x28);
        FUN_10069565(p->data_0x24);

        p->data_0x24 = 0;
        p->size_0x28 = 0;
        p->field_0x2c = 0;

        FUN_10047aa0();
        FUN_10064560();
        FUN_10069565(p);
    }

    // Zera vetor/estrutura A.
    this->vecA_begin = 0;
    this->vecA_end   = 0;
    this->vecA_cap   = 0;

    i = 0;
    while (true) {
        // Se vetor B estiver vazio ou índice fora do tamanho, encerra.
        if (this->vecB_begin == NULL ||
            i >= (this->vecB_end - this->vecB_begin) / 4) {

            FUN_10054050();
            FUN_10069565(this->vecB_begin);

            this->vecB_begin = 0;
            this->vecB_end   = 0;
            this->vecB_cap   = 0;

            FUN_10069565(this->field_0xe8);
            this->field_0xe8 = 0;
            this->field_0xec = 0;
            this->field_0xf0 = 0;

            FUN_100446a0();
            return;
        }

        obj = this->vecB_begin[i];

        if (obj != NULL) {
            // Método virtual no slot de offset 0x1c.
            if (obj->vtable_method_0x1c()) {
                inserted = FUN_100449f0(&this->vecA_begin);

                // Método virtual no slot de offset 0x18.
                obj->vtable_method_0x18(inserted + 0x24);

                ++i;
                continue; // reinicia a iteração, pois o vetor pode ter mudado
            }

            this->vecB_begin[i] = 0;
        }

        ++i;
    }
}
```

## Observações de inferência
- Os nomes de funções e classes são desconhecidos; os papéis acima são inferidos pelo padrão de uso.
- `param_1[0x47..0x49]` e `param_1[0x4b..0x4d]` são tratados como vetores de 3 campos, mas a semântica exata (início/fim/capacidade) é inferência.
- A chamada `FUN_100449f0(param_1 + 0x47)` é interpretada como inserção/alocação em um vetor, porque seu retorno é usado como base para `+0x24`.
- `FUN_100446a0()` é interpretada como destrutor base ou limpeza final, por ser a última chamada antes do retorno.