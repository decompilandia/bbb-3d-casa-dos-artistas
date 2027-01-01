# Relatório de Análise — `FUN_1007f5ba`

## 1. Identificação

| Item | Valor |
|---|---|
| Nome no binário | `FUN_1007f5ba` |
| Endereço | `0x1007F5BA` |
| Nome provável | `Cmd_DispatchValidado` / `ExecutarComHandleValido` **(inferência)** |
| Justificativa do nome | A rotina é um *wrapper* genérico: valida um índice/handle contra uma tabela global, e só então repassa os argumentos ao handler real (`FUN_1007f61f`). É o padrão clássico de "ponte de comando com verificação de handle" em Blitz3D/BBB. |
| Retorno | Resultado do handler (sucesso) ou `-1` (falha) |

---

## 2. Assinatura e parâmetros

```c
int FUN_1007f5ba(uint param_1, undefined4 param_2, undefined4 param_3)
```

| Parâmetro | Tipo | Papel provável |
|---|---|---|
| `param_1` | `uint` | **Índice / handle** de um item na tabela global (é o valor usado como índice na página e no bit de validade). **(inferência)** |
| `param_2` | `int` | Argumento extra do comando — **repassado sem alteração** ao handler. |
| `param_3` | `int` | Argumento extra do comando — **repassado sem alteração** ao handler. |

> A convenção de chamada não é determinável pelo pseudocódigo do Ghidra; os três argumentos aparecem como inteiros/`uint`. **(inferência)**

---

## 3. Globais e estruturas envolvidas

### 3.1 `DAT_1012F920` — limite/contagem da tabela
- Global de 4 bytes.
- Usado como **corte superior** do índice: `param_1 < DAT_1012F920`.
- Interpretado como *quantidade de entradas válidas* (ou capacidade alocada) da tabela. **(inferência)**

### 3.2 `DAT_1012F820` — tabela de páginas (array de ponteiros)
- Array de **ponteiros de 4 bytes**, um por página.
- Índice da página: `param_1 >> 5` → **32 entradas por página**.
- O valor lido é tratado como ponteiro para um bloco de registros.

```
DAT_1012F820[0] ──► ┌─────────────────────────┐
                    │ registro 0  (0x24 bytes)│
DAT_1012F820[1] ──► │ registro 1  (0x24 bytes)│  ... 32 registros
DAT_1012F820[2] ──► │ ...                     │
                    └─────────────────────────┘
```

### 3.3 Registro (entrada) da tabela
- **Tamanho do stride: `0x24` (36 bytes)** por registro.
- Endereço do registro: `pagina + 4 + (param_1 & 0x1F) * 0x24`
- **Offset `+0x04` dentro do registro**: byte de *flags*.
  - **Bit 0 (`& 0x01`)** = flag de **validade / "em uso" / "ativo"**. **(inferência)**
  - Bits 1..7 do mesmo byte não são inspecionados aqui.

> Observação: o `+4` no cálculo do endereço indica que o byte de flags **não está no início** do registro — há 4 bytes de cabeçalho/campo anterior antes dele. O conteúdo desses 4 bytes iniciais não é lido por esta função.

---

## 4. Passo a passo

1. **Verificação de faixa** — compara `param_1` com `DAT_1012F920`. Se `param_1 >= DAT_1012F920`, o índice está fora da tabela e o fluxo salta direto para o bloco de falha.
2. **Cálculo do endereço do registro** — combina o deslocamento de página (`param_1 >> 5`) com o deslocamento intra-página (`(param_1 & 0x1F) * 0x24 + 4`).
3. **Teste do bit de validade** — lê **1 byte** no endereço calculado e testa o bit 0. Se for 0, o item não existe/está livre → bloco de falha.
4. **Pré-operação** — chama `FUN_100859c1(param_1)`. Pelo par simétrico com `FUN_10085a20`, trata-se de um **"adquirir"/"travar"/"iniciar"** sobre o item. **(inferência)**
5. **Execução do handler real** — chama `FUN_1007F61F(param_1, param_2, param_3)` e guarda o retorno em `uVar1`.
6. **Pós-operação** — chama `FUN_10085a20(param_1)`, o **"liberar"/"destravar"/"finalizar"** correspondente. **(inferência)**
7. **Retorno de sucesso** — devolve o valor produzido pelo handler.
8. **Bloco de falha** (índice inválido **ou** bit de validade limpo):
   - `FUN_1007AB41()` → grava `9` no slot retornado.
   - `FUN_1007AB4A()` → grava `0` no slot retornado.
   - Retorna `-1` (`0xFFFFFFFF`).

> **Nota de curto-circuito:** as duas condições do `if` são avaliadas em curto-circuito (`&&`). O acesso à memória da tabela **só ocorre** se `param_1 < DAT_1012F920`, o que garante que não há leitura fora dos limites.

---

## 5. Chamadas importantes

| Função | Papel | Confiança |
|---|---|---|
| `FUN_1007F61F(param_1, param_2, param_3)` | **Handler real** do comando/opção. Recebe os argumentos intactos; seu retorno é o valor de saída da função. | Alta (é a única chamada que consome os 3 args) |
| `FUN_100859C1(param_1)` | Pré-operação sobre o item — provável *lock* / *begin* / aquisição de referência. | Média **(inferência)** |
| `FUN_10085A20(param_1)` | Pós-operação — provável *unlock* / *end* / liberação. Endereços adjacentes a `FUN_100859C1` reforçam o par. | Média **(inferência)** |
| `FUN_1007AB41()` | Retorna ponteiro para um slot gravável; aqui recebe o valor **`9`**. | Baixa **(inferência)** |
| `FUN_1007AB4A()` | Retorna ponteiro para um slot gravável; aqui recebe o valor **`0`**. | Baixa **(inferência)** |

### Sobre `FUN_1007AB41` / `FUN_1007AB4A`
São duas funções **adjacentes no binário** (diferença de `0x07` bytes), ambas do tipo "devolve ponteiro para slot gravável". As hipóteses mais prováveis, nenhuma confirmável apenas por este pseudocódigo:

- **(inferência A)** Registro de **código de erro/status**: `9` seria um valor de enumeração de erro (ex.: "handle inválido") e `0` a limpeza de um campo secundário.
- **(inferência B)** Empilhamento em um **buffer temporário/pilha de resultados** do interpretador Blitz3D, gravando dois valores de saída antes de abortar.

O valor literal `9` é constante e não parametrizado — não é possível mapeá-lo a um enum sem analisar as demais funções que chamam esses helpers.

---

## 6. Pontos de atenção

- **Não há validação de `param_2`/`param_3`** nesta camada; a responsabilidade é do handler `FUN_1007F61F`.
- O par `FUN_100859C1` / `FUN_10085A20` **não está protegido por `try/finally`** no pseudocódigo: se `FUN_1007F61F` puder lançar exceção ou sair por `longjmp`, o par de liberação pode não executar. **(inferência — depende da convenção do binário)**
- O bit de validade é testado **após** a checagem de faixa, mas a tabela de páginas (`DAT_1012F820`) pode conter ponteiros nulos para páginas nunca alocadas — o código **não verifica** isso. Se `DAT_1012F920` puder exceder o que está realmente alocado, há risco de leitura inválida. **(inferência)**

---

## 7. Pseudocódigo limpo

```c
/* Tabela global de itens (inferência):
 *   DAT_1012F920 : uint  -> quantidade/capacidade de entradas
 *   DAT_1012F820 : void** -> tabela de páginas, 32 itens por página
 *   Registro     : 0x24 (36) bytes
 *     +0x04      : byte de flags, bit0 = item válido/em uso
 */

#define ITENS_POR_PAGINA   32      /* 1 << 5  */
#define TAM_REGISTRO       0x24    /* 36 bytes */
#define OFF_FLAGS          0x04
#define FLAG_VALIDO        0x01

int FUN_1007F5BA(unsigned int indice, int arg2, int arg3)
{
    unsigned char *registro;
    int             resultado;

    /* --- 1. Validação do índice --- */
    if (indice >= DAT_1012F920)
        goto falha;

    /* --- 2. Resolução do registro na tabela de páginas --- */
    registro = ((unsigned char **)DAT_1012F820)[indice >> 5]   /* página   */
             + OFF_FLAGS
             + (indice & (ITENS_POR_PAGINA - 1)) * TAM_REGISTRO;

    /* --- 3. Teste do bit de validade --- */
    if ((*registro & FLAG_VALIDO) == 0)
        goto falha;

    /* --- 4..6. Execução protegida --- */
    FUN_100859C1(indice);                              /* adquirir / lock   */
    resultado = FUN_1007F61F(indice, arg2, arg3);      /* handler real      */
    FUN_10085A20(indice);                              /* liberar / unlock  */

    return resultado;

falha:
    /* --- 8. Caminho de erro: handle inválido --- */
    *(int *)FUN_1007AB41() = 9;      /* código de status/erro (inferência) */
    *(int *)FUN_1007AB4A() = 0;      /* campo secundário zerado (inferência) */
    return -1;
}
```

### Versão equivalente com `if/else` (mesma semântica)

```c
int FUN_1007F5BA(unsigned int indice, int arg2, int arg3)
{
    if (indice < DAT_1012F920) {
        unsigned char *r = ((unsigned char **)DAT_1012F820)[indice >> 5]
                         + 0x04 + (indice & 0x1F) * 0x24;

        if (*r & 0x01) {
            FUN_100859C1(indice);
            int ret = FUN_1007F61F(indice, arg2, arg3);
            FUN_10085A20(indice);
            return ret;
        }
    }

    *(int *)FUN_1007AB41() = 9;
    *(int *)FUN_1007AB4A() = 0;
    return -1;
}
```

---

## 8. Resumo executivo

`FUN_1007F5BA` é um **dispatcher com validação de handle**: converte um índice em endereço dentro de uma **tabela paginada de registros de 36 bytes** (32 por página, base em `DAT_1012F820`, limite em `DAT_1012F920`), confere o **bit 0 do byte de flags no offset `+0x04`** do registro, e — apenas se o item existir — executa o handler `FUN_1007F61F` dentro de um par de chamadas de aquisição/liberação (`FUN_100859C1` / `FUN_10085A20`). Em qualquer caso de handle inválido, grava os valores `9` e `0` em dois slots obtidos de helpers adjacentes e retorna `-1`.