# Relatório de Análise — `FUN_100fa8bd`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100FA8BD` |
| Assinatura Ghidra | `uint FUN_100fa8bd(uint param_1)` |
| Nome provável | `CharParaMinusculo` / `MapearCharMinusculo` (inferência) |
| Alternativas plausíveis | `ToLowerCaseChar`, `TraduzCharTeclado`, `NormalizarChar` (inferência) |
| Tipo real do parâmetro | `ushort` (16 bits úteis) — o valor é sempre mascarado com `0xFFFF` antes de ser usado |
| Tipo real do retorno | `ushort` (código de caractere convertido) |

**Justificativa do nome:** a função recebe um código de caractere de 16 bits, trata explicitamente o intervalo `0x41..0x5A` (`'A'..'Z'`) somando `+0x20` (conversão ASCII maiúscula → minúscula) e, quando existe uma tabela global associada, delega a conversão a uma rotina de busca. O padrão é típico de normalização de texto/entrada de teclado em motores da época do Blitz3D.

---

## 2. Parâmetros

| Parâmetro | Uso observado | Observação |
|---|---|---|
| `param_1` | Código de caractere de entrada | Somente os 16 bits baixos importam (`uVar1 = (ushort)param_1`). Bits altos são preservados em **um** caminho (ver §6) |

---

## 3. Globais e estruturas envolvidas

| Símbolo | Tipo provável | Papel |
|---|---|---|
| `DAT_101333a8` | Ponteiro (`void*`) | Tabela de mapeamento/normalização de caracteres. Quando `NULL`, a função cai no caminho ASCII puro (inferência) |
| `0x100` (constante) | Inteiro | Limite de caractere estendido (`ch < 0x100`) **e** tamanho/contagem de entradas passado a `FUN_100fa932` (inferência) |
| `local_6` | `ushort` na pilha | Saída (out-param) preenchido por `FUN_100fa932`; **não inicializado** — só é lido quando a chamada retorna ≠ 0 |

Nenhum offset de estrutura é acessado diretamente nesta função; todo o acesso a dados ocorre por meio das duas sub-rotinas chamadas.

---

## 4. Chamadas importantes

### `FUN_100fab3b(param_1, 1)` → `int`
- Predicado de admissibilidade: responde "este caractere deve/passa a ser tratado pela tabela?" (inferência).
- Retorno `0` ⇒ a função **aborta** a conversão e devolve o caractere original.
- Só é chamada quando `param_1 < 0x100`.

### `FUN_100fa932(DAT_101333a8, 0x100, &param_1, 1, &local_6, 1, 0)` → `int`
Assinatura provável (inferência):

```c
int FUN_100fa932(void *tabela, int tamanhoTabela,
                 void *chave,  int tamanhoChave,
                 void *saida,  int tamanhoSaida,
                 int flags);
```

- Semântica provável: **busca/conversão de chave em tabela**, escrevendo o resultado em `saida` (inferência).
- Retorno ≠ 0 ⇒ sucesso; o valor convertido fica em `local_6`.
- Retorno == 0 ⇒ falha; mantém-se o caractere original.

---

## 5. Passo a passo

1. **Truncamento:** isola os 16 bits baixos de `param_1` em `uVar1`.
2. **Sentinela:** se `uVar1 == 0xFFFF`, retorna `param_1` imediatamente (valor reservado/nenhum caractere — inferência).
3. **Teste da tabela global (`DAT_101333a8`):**
   - **Caso A — tabela ausente (`== 0`):**
     - Se `0x40 < uVar1 < 0x5b`, ou seja `0x41..0x5A` (`'A'..'Z'`), retorna `param_1 + 0x20` (minúscula ASCII).
     - Fora desse intervalo, cai para o `return` final e devolve `param_1` inalterado.
   - **Caso B — tabela presente (`!= 0`):**
     1. Se `uVar1 < 0x100`: chama `FUN_100fab3b(param_1, 1)`. Se retornar `0`, devolve `param_1 & 0xFFFF` (caractere não tratado).
     2. Se `uVar1 >= 0x100`, **pula** o predicado e vai direto para a busca (comportamento assimétrico — ver §6).
     3. Chama `FUN_100fa932(DAT_101333a8, 0x100, &param_1, 1, &local_6, 1, 0)`.
     4. Mascara `param_1 = param_1 & 0xFFFF`.
     5. Se o retorno for ≠ 0, substitui o resultado por `local_6`.
4. **Retorno:** caractere convertido (ou o original).

---

## 6. Observações e pontos de atenção

- **Assimetria de mascaramento:** no caminho ASCII (`DAT_101333a8 == 0`) o retorno é `param_1 + 0x20` **sem** máscara de 16 bits; nos demais caminhos o valor é mascarado com `0xFFFF`. Se os bits altos do parâmetro nunca forem usados, é inofensivo; caso contrário, é uma inconsistência do compilador/origem (inferência).
- **Salto do predicado:** para `param_1 >= 0x100` a verificação `FUN_100fab3b` é ignorada e a busca na tabela é executada mesmo assim. Pode ser intencional (caracteres Unicode/estendidos sempre passam pelo mapeador) ou resquício da lógica original (inferência).
- **`local_6` não inicializado:** seguro apenas porque a leitura é condicionada a `iVar2 != 0`.
- **`0xFFFF` como sentinela:** sugere que a função é chamada em lote sobre buffers de texto onde `0xFFFF` marca "fim"/"nenhum caractere" (inferência).

---

## 7. Pseudocódigo limpo

```c
// Converte um código de caractere para sua forma normal/minúscula,
// usando a tabela global de mapeamento quando ela existir.
ushort CharNormalizar(ushort ch)
{
    // Sentinela: caractere reservado, nada a fazer
    if (ch == 0xFFFF)
        return ch;

    if (g_TabelaMapeamento == NULL) {
        // Fallback ASCII: 'A'..'Z' -> 'a'..'z'
        if (ch >= 0x41 && ch <= 0x5A)
            return ch + 0x20;
        return ch;
    }

    // Caracteres de 8 bits só seguem adiante se o predicado autorizar
    if (ch < 0x100) {
        if (!CharEhTratavel(ch, 1))          // FUN_100fab3b
            return ch;
    }

    ushort resultado;
    if (BuscarNaTabela(g_TabelaMapeamento,   // FUN_100fa932
                       0x100,
                       &ch, 1,
                       &resultado, 1,
                       0)) {
        return resultado;
    }

    return ch;
}
```

---

## 8. Resumo executivo

`FUN_100fa8bd` é uma rotina de **normalização de caractere** (inferência: conversão para minúsculas). Ela possui dois caminhos: um *fallback* puramente ASCII quando a tabela global `DAT_101333a8` não está carregada, e um caminho baseado em tabela que valida o caractere (`FUN_100fab3b`) e o resolve por busca (`FUN_100fa932`). O valor `0xFFFF` funciona como sentinela de "sem caractere".