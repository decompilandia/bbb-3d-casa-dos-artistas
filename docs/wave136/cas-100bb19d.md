# Relatório de Análise — `FUN_100bb19d`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100BB19D` |
| Nome atual (binário) | `FUN_100bb19d` |
| Nome provável | `AplicarEmPares` / `ProcessarListasParalelas` *(inferência)* |
| Assinatura reconstruída | `void AplicarEmPares(int* baseA, int idxA, int* baseB, int idxB, int contagem, int contexto)` |
| Retorno | `void` (nenhum valor devolvido) |
| Efeitos colaterais | Nenhum sobre as listas (apenas leitura); todo efeito vem de `FUN_10099c40` |

**Natureza da função:** é um *loop utilitário* (helper) que percorre **duas listas paralelas simultaneamente** e aplica uma operação de terceiros a cada par de elementos. Não contém lógica de domínio própria — é um invólucro de iteração.

---

## 2. Parâmetros

| Parâmetro | Tipo Ghidra | Tipo provável | Papel |
|---|---|---|---|
| `param_1` | `int` | `int*` / `DWORD*` | Ponteiro base da **Lista A** |
| `param_2` | `int` | `int` | **Índice inicial** (offset em elementos) na Lista A |
| `param_3` | `int` | `int*` / `DWORD*` | Ponteiro base da **Lista B** |
| `param_4` | `int` | `int` | **Índice inicial** (offset em elementos) na Lista B |
| `param_5` | `int` | `int` | **Contagem** de iterações (número de pares) |
| `param_6` | `undefined4` | `int` / `void*` | Argumento de contexto repassado **inalterado** a cada chamada *(inferência)* |

> Observação: `param_2` e `param_4` são **índices**, não ponteiros — o Ghidra os multiplicou por 4 ao compor as expressões `param_1 + param_2*4` e `param_3 + param_4*4`. Isso confirma que os elementos têm **4 bytes** (`DWORD`/`int`/handle).

---

## 3. Passo a passo

1. **Composição do ponteiro A:** `puVar3 = param_1 + param_2 * 4`
 → calcula o endereço do primeiro elemento a processar em A (base + índice × tamanho do elemento).
2. **Composição do ponteiro B:** `puVar4 = param_3 + param_4 * 4`
 → idem para a Lista B. Os dois índices são **independentes**, ou seja, as listas podem começar em posições diferentes (permite processar subfaixas desalinhadas).
3. **Guarda de contagem:** `if (0 < param_5)`
 → se a contagem for **zero ou negativa**, a função sai imediatamente sem iterar. Isso é um laço `do/while` protegido por teste prévio, típico de `for (i = 0; i < n; i++)` compilado.
4. **Corpo do laço** (repetido `param_5` vezes):
 a. `uVar1 = *puVar3` → lê o elemento corrente de **A**.
 b. `uVar2 = *puVar4` → lê o elemento corrente de **B**.
 c. `puVar3++` e `puVar4++` → avança **ambos** os ponteiros em 1 elemento (4 bytes). Os incrementos ocorrem **antes** da chamada, mas isso é irrelevante pois os valores já foram copiados para registradores.
 d. `FUN_10099c40(uVar2, uVar1, param_6)` → chama a rotina de domínio com **(elementoB, elementoA, contexto)**.
 e. `param_5--` → decrementa o contador.
 f. Repete enquanto `param_5 != 0`.
5. **Retorno:** `void` — o valor de retorno de `FUN_10099c40` é **descartado** em todas as iterações.

---

## 4. Detalhe relevante: inversão da ordem dos argumentos

A chamada é feita como `FUN_10099c40(B[i], A[i], ctx)`, e **não** `(A[i], B[i], ctx)`.

Isso indica que, na assinatura real de `FUN_10099c40`, o **primeiro** parâmetro é o que vem da Lista B (`param_3`) e o **segundo** é o que vem da Lista A (`param_1`). Ou seja, quem chama esta função passa as listas em ordem "destino, origem" (ou "chave, valor" invertido). *(inferência)*

---

## 5. Globais, estruturas e offsets

- **Nenhum global é acessado** diretamente nesta função — todo o estado entra por parâmetro.
- **Nenhuma estrutura nomeada** é manipulada; o acesso é puramente aritmético sobre `DWORD*`.

| Expressão | Significado |
|---|---|
| `param_1 + param_2 * 4` | `&ListaA[idxA]` — tamanho do elemento = 4 bytes |
| `param_3 + param_4 * 4` | `&ListaB[idxB]` — tamanho do elemento = 4 bytes |
| `puVar3 + 1` | avanço de 1 elemento (= +4 bytes) |
| `puVar4 + 1` | avanço de 1 elemento (= +4 bytes) |

**Conclusão estrutural:** ambas as listas são **vetores planos de 32 bits** (não são structs maiores). Em contexto Blitz3D/BBB3D, candidatos prováveis para o conteúdo dos elementos: *handles* de objetos/entidades, IDs de recursos, índices de tabela ou ponteiros compactados. *(inferência)*

---

## 6. Chamadas importantes

| Alvo | Papel | Observações |
|---|---|---|
| `FUN_10099c40(a, b, ctx)` | Rotina de domínio executada **uma vez por par** | Recebe `B[i]`, `A[i]` e o contexto opaco `param_6`. Retorno ignorado. Não há verificação de erro. |

`FUN_10099c40` é o ponto único onde o trabalho real acontece; sem analisá-la, o significado semântico exato desta função permanece indeterminado. Pelos padrões de "duas listas paralelas + contexto", hipóteses plausíveis: inserção/busca em mapa ou hash, cópia/associação de pares chave→valor, ou registro de relacionamento entre dois conjuntos de entidades. *(inferência)*

---

## 7. Riscos e observações de robustez

- **Sem validação de ponteiros:** `param_1` e `param_3` são desreferenciados sem checagem de nulidade.
- **Sem verificação de limites:** nada impede que `idxA + contagem` ultrapasse o fim alocado da Lista A (ou o mesmo para B) → leitura fora dos limites se o chamador passar contagem inconsistente.
- **Contagem negativa é segura:** a guarda `0 < param_5` evita iteração, mas também significa que um erro de sinal passa silenciosamente (nenhum processamento, sem erro reportado).
- **Pressuposto de tamanhos iguais:** as duas listas são percorridas com o mesmo passo (4 bytes) e a mesma contagem, portanto devem ser paralelas e do mesmo tipo.

---

## 8. Pseudocódigo limpo

```c
// Percorre duas listas paralelas de 32 bits e aplica FUN_10099c40 a cada par.
// baseA/idxA : lista de origem A e seu índice inicial
// baseB/idxB : lista de origem B e seu índice inicial
// contagem   : número de pares a processar
// contexto   : valor opaco repassado sem alteração a cada iteração
void AplicarEmPares(int *baseA, int idxA,
                    int *baseB, int idxB,
                    int  contagem, int contexto)
{
    int *pA = baseA + idxA;   // &ListaA[idxA]
    int *pB = baseB + idxB;   // &ListaB[idxB]

    if (contagem <= 0)
        return;

    do {
        int elemA = *pA;      // elemento corrente de A
        int elemB = *pB;      // elemento corrente de B

        pA++;                 // avança 1 elemento (4 bytes)
        pB++;

        FUN_10099c40(elemB, elemA, contexto);  // ordem B, A — retorno descartado

        contagem--;
    } while (contagem != 0);
}
```

### Equivalente em laço indexado (forma mais legível)

```c
for (int i = 0; i < contagem; i++) {
    FUN_10099c40( baseB[idxB + i], baseA[idxA + i], contexto );
}
```

---

## 9. Resumo executivo

`FUN_100bb19d` é um **iterador genérico sobre duas listas paralelas de 32 bits**, com índices iniciais independentes e contagem explícita. Ele não guarda estado global nem modifica as listas: apenas extrai o par `(B[i], A[i])` e o delega a `FUN_10099c40`, junto com um argumento de contexto fixo. O nome funcional mais adequado é algo como *AplicarEmPares* / *ProcessarListasParalelas* *(inferência)*; o significado de negócio só pode ser confirmado analisando `FUN_10099c40` e os locais que chamam esta função.