# Relatório de Análise — `FUN_100cb2e9`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100CB2E9` |
| Nome atual (decompilador) | `FUN_100cb2e9` |
| Nome provável | `SetEntityIntValue` / `SetActorParam` (definir valor inteiro limitado em uma entidade) **(inferência)** |
| Assinatura provável | `int SetEntityIntValue(void* entidade, int valor)` |
| Convenção | `__cdecl`/`__thiscall` não determinável pelo pseudocódigo **(inferência)** |
| Retorno | `1` = sucesso, `0` = falha (padrão booleano) **(inferência)** |

---

## 2. Parâmetros

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `param_1` | `int` (ponteiro) | Ponteiro para uma estrutura grande de entidade/objeto (campos observados até o offset `0xB44`). Pode ser `NULL`. **(inferência)** |
| `param_2` | `int` | Valor inteiro a ser gravado; é **limitado (clampado)** no intervalo `[0, 0x100]` = `[0, 256]`. **(inferência)** |

---

## 3. Passo a passo

1. **Obtenção de um ID de referência**
   - Chama `FUN_100CE919()` (sem argumentos visíveis na descompilação) e guarda o resultado em `iVar1`.
   - Provavelmente um *getter* do ID/índice da entidade "atual", "selecionada" ou "em foco". **(inferência)**

2. **Zerar o código de status global**
   - Compara `*(int*)(PTR_DAT_1011b8C4 + 0x1C)` com `iVar1`.
   - Se forem **iguais**, escreve `0` em `DAT_101337D8`.
   - Ou seja: quando a entidade referenciada pelo ponteiro global é a mesma retornada pelo getter, o código de status é limpo (zerado). **(inferência)**
   - Observação: essa escrita **não interrompe** o fluxo — a função continua e pode sobrescrever esse `0` logo em seguida.

3. **Validação da entidade**
   - Se `param_1 == 0` **ou** `*(char*)(param_1 + 0xB44) == 0`:
     - `DAT_101337D8 = 0x0E` (14) — código de erro.
     - Retorna `0`.
   - O byte em `0xB44` funciona como flag de "entidade válida / inicializada / ativa". **(inferência)**
   - `0x0E` (14) sugere um enum de erros; aqui significa algo como "entidade inválida ou não inicializada". **(inferência)**

4. **Limitação do valor (clamp)**
   - Se `param_2 > 0x100` → `param_2 = 0x100`.
   - Se `param_2 < 0` → `param_2 = 0`.
   - Resultado: valor sempre em `[0, 256]`.

5. **Gravação do valor**
   - `*(int*)(param_1 + 0x4B4) = param_2` — o campo inteiro da entidade recebe o valor já limitado.

6. **Notificação / atualização condicional**
   - Se `*(char*)(param_1 + 0x30) == 0x05` (byte de "tipo" ou "estado" da entidade), chama `FUN_100D3CD9(param_1)`.
   - Interpretado como um *refresh* / *rebuild* / *reapply* específico para o tipo 5 (ex.: reconstruir something após mudança de parâmetro). **(inferência)**

7. **Retorno**
   - Retorna `1` (sucesso).

---

## 4. Globais e estruturas (offsets observados)

### Globais

| Símbolo | Tipo | Papel aparente |
|---|---|---|
| `DAT_101337D8` | `int` | **Código de status/erro global**. Recebe `0` (ok) ou `0x0E` (erro de validação). Lido por outra parte do programa. **(inferência)** |
| `PTR_DAT_1011B8C4` | `int*` | Ponteiro para uma estrutura global (ex.: contexto/gerenciador/sessão). Seu campo `+0x1C` é comparado com o retorno de `FUN_100CE919`. **(inferência)** |

### Estrutura de `param_1` (entidade)

| Offset | Tamanho | Uso observado |
|---|---|---|
| `0x030` | 1 byte | Byte de **tipo/estado**; valor `0x05` dispara `FUN_100D3CD9`. **(inferência)** |
| `0x4B4` | 4 bytes (`int`) | **Campo de destino** — recebe o valor limitado. **(inferência)** |
| `0xB44` | 1 byte | Flag de **validade/atividade** da entidade. **(inferência)** |

### Estrutura apontada por `PTR_DAT_1011B8C4`

| Offset | Tamanho | Uso observado |
|---|---|---|
| `0x1C` | 4 bytes (`int`) | ID comparado com o retorno de `FUN_100CE919`. **(inferência)** |

---

## 5. Chamadas importantes

| Função | Papel aparente |
|---|---|
| `FUN_100CE919()` | *Getter* de ID (entidade atual/selecionada/foco). Sem argumentos visíveis. **(inferência)** |
| `FUN_100D3CD9(param_1)` | Rotina de atualização/reconstrução chamada apenas quando o tipo da entidade é `5`. **(inferência)** |

---

## 6. Pseudocódigo limpo

```c
/*
 * FUN_100cb2e9 — define um valor inteiro limitado em [0,256] para uma entidade.
 * Retorna 1 em sucesso, 0 se a entidade for inválida/nula.
 * Escreve o código de status global em DAT_101337D8 (0 = ok, 0x0E = erro).
 */
int FUN_100cb2e9(void *entidade, int valor)
{
    int idAtual;

    /* 1) Consulta o ID de referência global */
    idAtual = FUN_100ce919();

    /* 2) Se a entidade registrada no contexto global é a mesma, limpa o status */
    if (*(int *)((char *)PTR_DAT_1011b8c4 + 0x1c) == idAtual) {
        DAT_101337d8 = 0;
    }

    /* 3) Valida a entidade */
    if (entidade == NULL || *(char *)((char *)entidade + 0xb44) == 0) {
        DAT_101337d8 = 0xe;      /* 14 = entidade inválida/não inicializada (inferência) */
        return 0;
    }

    /* 4) Limita o valor ao intervalo [0, 256] */
    if (valor > 0x100) {
        valor = 0x100;
    }
    if (valor < 0) {
        valor = 0;
    }

    /* 5) Grava o valor no campo da entidade */
    *(int *)((char *)entidade + 0x4b4) = valor;

    /* 6) Se o tipo da entidade for 5, atualiza/reconstrói (inferência) */
    if (*(char *)((char *)entidade + 0x30) == 0x05) {
        FUN_100d3cd9(entidade);
    }

    return 1;
}
```

---

## 7. Observações e incertezas

- **Ordem das escritas em `DAT_101337D8`:** o zeramento (passo 2) acontece *antes* da validação, portanto pode ser imediatamente sobrescrito por `0x0E`. Isso indica que o global é um "último erro/status" e não um contador. **(inferência)**
- **Ausência de argumentos em `FUN_100CE919()`:** pode ser um getter sem parâmetros reais, ou a descompilação pode ter perdido argumentos passados em registradores. Não foi possível confirmar.
- **Significado semântico do campo `0x4B4`:** o clamp em `[0, 256]` sugere um valor percentual/quantidade/nível, mas o nome real é desconhecido. **(inferência)**
- **Tipo `5` em `0x30`:** o número de tipos possíveis da entidade não é determinável a partir desta função isolada. **(inferência)**
- Nenhum offset ou nome foi inventado; todos os campos citados constam literalmente no pseudocódigo de origem.