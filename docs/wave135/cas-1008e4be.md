# Relatório de tradução — `FUN_1008e4be`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1008E4BE` |
| Nome atual (símbolo) | `FUN_1008e4be` |
| Tipo detectado | *Wrapper* / função intermediária (encadeadora de 3 chamadas) |
| Nome provável sugerido | `Aux_ExecutarOperacao_117_Retornar64` **(inferência)** |
| Justificativa do nome | A função não contém lógica própria: apenas encadeia três subchamadas e copia 8 bytes para o destino. O código imediato `0x75` (117) sugere um identificador de operação/tipo **(inferência)**. |

---

## 2. Assinatura provável

```c
void FUN_1008e4be(
    void  *param_1,   // [saída]  destino de 8 bytes
    int    param_2,   // repassado adiante
    int    param_3,   // repassado adiante
    int   *param_4,   // ponteiro p/ estrutura; lê o campo +0x0C
    int    param_5,   // repassado adiante
    int    param_6    // repassado à 1ª subchamada
);
```

A função **não retorna valor** (`void`); o resultado é escrito em `param_1`.

---

## 3. Parâmetros (leitura detalhada)

| Parâmetro | Uso observado | Observação |
|---|---|---|
| `param_1` | Escrito no final: `*param_1` e `param_1[1]` (2 × 4 bytes = 8 bytes) | Buffer de saída. Os 8 bytes podem ser um `double`, dois `int32`, um par (ponteiro + índice) ou um valor de 64 bits **(inferência)** |
| `param_2` | Passado como 2º argumento de `FUN_1008f0cc` | Sem transformação |
| `param_3` | Passado como 3º argumento de `FUN_1008f0cc` | Sem transformação |
| `param_4` | Lido em `*(param_4 + 0xC)`; também repassado a `FUN_1008f0cc` | Ponteiro para uma estrutura/objeto. O campo `+0x0C` alimenta a 1ª subchamada **(inferência: campo de tipo/id/handle)** |
| `param_5` | Passado como 5º argumento de `FUN_1008f0cc` | Sem transformação |
| `param_6` | Passado como 4º argumento de `FUN_10092db7` | Sem transformação |

---

## 4. Locais na pilha (frame)

| Símbolo | Tamanho | Offset relativo | Uso |
|---|---|---|---|
| `local_54` | 64 bytes | `[-0x54 .. -0x14]` | Buffer de saída da 2ª subchamada (`FUN_1009dd2f`) |
| `local_14` | 8 bytes | `[-0x14 .. -0xC]` | Buffer de saída passado como 1º argumento de `FUN_1008f0cc` |
| `local_c` | 8 bytes | `[-0xC .. -0x4]` | Buffer de saída da 1ª subchamada (`FUN_10092db7`) |

Total de locais: `0x54` bytes. Há um resíduo de 4 bytes entre `-0x04` e `0x00` não nomeado pelo Ghidra (possível espaço de alinhamento ou registro salvo) **(inferência)**.

---

## 5. Passo a passo

1. **Resolução inicial**
   `uVar1 = FUN_10092db7(&local_c, 0x75, *(param_4 + 0x0C), param_6);`
   É passada a constante `0x75` (117), o conteúdo do campo `+0x0C` da estrutura em `param_4` e `param_6`. A função devolve um valor que é tratado como inteiro/`undefined4`, mas que na prática pode ser um *handle* ou ponteiro comprimido **(inferência)**. O buffer `local_c` recebe um dado auxiliar não utilizado depois.

2. **Conversão / materialização**
   `uVar1 = FUN_1009dd2f(&local_54, uVar1);`
   O valor do passo 1 é convertido em uma estrutura de **64 bytes** gravada em `local_54`. O retorno da própria conversão (novo `uVar1`) é o que segue adiante — ou seja, `uVar1` é **sobrescrito**, não é o mesmo valor do passo 1.

3. **Execução principal**
   `puVar2 = FUN_1008f0cc(&local_14, param_2, param_3, param_4, param_5, &local_54, uVar1);`
   Esta é a chamada "de trabalho": recebe os parâmetros originais (`param_2`…`param_5`), a estrutura de 64 bytes produzida no passo 2 e o valor reconvertido do passo 2. O 1º argumento (`&local_14`) tem papel de buffer de saída, e o retorno é um **ponteiro** para o resultado.

4. **Cópia do resultado**
   `*param_1 = *puVar2;`
   `param_1[1] = puVar2[1];`
   Copia exatamente **8 bytes** (duas palavras de 32 bits) do retorno para o destino do chamador. Não há verificação de `NULL` em `puVar2` nem em `param_1` **(observação de robustez)**.

---

## 6. Globais e estruturas

- **Nenhuma variável global** é lida ou escrita diretamente nesta função.
- **Nenhum offset global** é referenciado.
- Únicos offsets de memória manipulados:
  - `param_4 + 0x0C` → **leitura** (campo de 4 bytes da estrutura de entrada).
  - `param_1 + 0x00` e `param_1 + 0x04` → **escrita** (8 bytes de saída).
  - `local_54` → estrutura temporária de 64 bytes (conteúdo produzido por `FUN_1009dd2f`).
- Estrutura de `param_4`: apenas o campo `+0x0C` é conhecido; o restante do layout é desconhecido **(não inventar)**.

---

## 7. Chamadas importantes

| Endereço | Papel provável | Argumentos | Retorno usado |
|---|---|---|---|
| `FUN_10092db7` | Resolver/consultar algo a partir de um código (`0x75`) e de um campo da estrutura | `&local_c`, `0x75`, `*(param_4+0xC)`, `param_6` | Sim — vira entrada de `FUN_1009dd2f` |
| `FUN_1009dd2f` | Converter/expandir o valor em uma estrutura de 64 bytes | `&local_54`, `uVar1` | Sim — vira entrada de `FUN_1008f0cc` |
| `FUN_1008f0cc` | Rotina principal: executa a operação e produz o resultado | `&local_14`, `param_2`, `param_3`, `param_4`, `param_5`, `&local_54`, `uVar1` | Sim — ponteiro para o resultado (8 bytes copiados) |

Cadeia de dados: `param_4+0xC` / `param_6` → `FUN_10092db7` → `FUN_1009dd2f` → `FUN_1008f0cc` → cópia de 8 bytes em `param_1`.

---

## 8. Observações e pontos de atenção

- A função é **puramente encadeadora**: qualquer comportamento interesting está nas três subchamadas, não aqui.
- `local_c` (8 bytes) é preenchido por `FUN_10092db7` mas **nunca lido** depois — pode ser descarte, saída secundária ou efeito colateral do próprio `FUN_10092db7` **(inferência)**.
- `uVar1` é reutilizado com semântica diferente em cada etapa; não assuma que é o mesmo identificador.
- A cópia final é fixa em 8 bytes; se `puVar2` for `NULL`, há estouro/falha de acesso.
- Não há tratamento de erro para as três chamadas.

---

## 9. Pseudocódigo limpo

```c
/*
 * FUN_1008e4be — wrapper que resolve um código de operação (0x75),
 * materializa uma estrutura de 64 bytes e executa a rotina principal,
 * copiando 8 bytes de resultado para o chamador.
 *
 * Todas as nomenclaturas marcadas com (inferência) são conjecturais.
 */

void FUN_1008e4be(void *saida,          /* param_1: destino de 8 bytes   */
                 int   arg2,            /* param_2                       */
                 int   arg3,            /* param_3                       */
                 int  *entidade,        /* param_4: lê campo +0x0C       */
                 int   arg5,            /* param_5                       */
                 int   arg6)            /* param_6                       */
{
    unsigned char buf_aux[8];     /* local_c  [-0x0C] */
    unsigned char buf_64[64];     /* local_54 [-0x54] */
    unsigned char buf_out[8];     /* local_14 [-0x14] */

    unsigned int  valor;          /* uVar1 */
    unsigned int *resultado;      /* puVar2 */

    /* 1) Resolve algo a partir do código 0x75 (117) e do campo +0x0C */
    valor = FUN_10092db7(buf_aux, 0x75, entidade[3], arg6);
    /*                                              ^^^^ offset 0x0C = 3 * 4 bytes */

    /* 2) Converte o valor em uma estrutura de 64 bytes */
    valor = FUN_1009dd2f(buf_64, valor);

    /* 3) Executa a operação principal; buf_out recebe o resultado */
    resultado = (unsigned int *)FUN_1008f0cc(buf_out,
                                             arg2,
                                             arg3,
                                             entidade,
                                             arg5,
                                             buf_64,
                                             valor);

    /* 4) Copia 8 bytes do resultado para o chamador */
    saida[0] = resultado[0];
    saida[1] = resultado[1];
}
```

> **Nota:** `entidade[3]` é apenas a forma legível de `*(entidade + 0x0C)`; o campo em si não foi identificado (possivelmente um id/tipo/handle — **inferência**).