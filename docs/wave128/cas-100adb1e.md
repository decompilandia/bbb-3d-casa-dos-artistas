# Relatório de Análise — `FUN_100adb1e`

## 1. Nome provável

**`ChecarAssinaturaPNG`** (alternativas: `IsPNGFile`, `Stream_CheckPNGMagic`, `VerificarCabecalhoPNG`)

**Justificativa:** os 8 bytes gravados em `local_14..local_d` formam exatamente `89 50 4E 47 0D 0A 1A 0A`, que é a **assinatura mágica de arquivo PNG** (`\x89PNG\r\n\x1a\n`). A função lê 8 bytes de um stream e compara com essa assinatura. (inferência — baseada no valor da constante, não em símbolos)

---

## 2. Assinatura e parâmetros

```c
bool FUN_100adb1e(undefined4 *param_1, undefined4 param_2);
```

| Parâmetro | Tipo declarado | Interpretação provável |
|---|---|---|
| `param_1` | `undefined4 *` | Ponteiro para uma **tabela de funções / vtable** (ou estrutura cujo primeiro campo é um ponteiro de função). O código faz `*param_1` e chama o resultado, ou seja, usa apenas o **primeiro slot** da tabela. (inferência) |
| `param_2` | `undefined4` | **Handle do stream/arquivo** de origem (passado como 4º argumento da chamada de leitura, no lugar de um `FILE*`/handle). (inferência) |

**Retorno:** `bool` — `1` (verdadeiro) se os 8 bytes lidos são idênticos à assinatura PNG; `0` caso contrário.

**Convenção de chamada:** cdecl (4 argumentos na pilha), típica de MSVC/Blitz3D.

---

## 3. Estrutura da pilha (buffers locais)

Ghidra nomeia os locais por deslocamento negativo a partir da base do frame. Os 16 bytes formam **um único bloco contíguo** dividido em duas metades:

| Faixa | Offsets | Tamanho | Papel |
|---|---|---|---|
| `local_14` … `local_d` | `-0x14` … `-0x0D` | 8 bytes | **Assinatura esperada** (constante PNG) |
| `local_c` … `local_5` | `-0x0C` … `-0x05` | 8 bytes | **Buffer de leitura** (destino do `read`) |

### Conteúdo de `local_14..local_d` (assinatura esperada)

| Byte | `local_14` | `local_13` | `local_12` | `local_11` | `local_10` | `local_f` | `local_e` | `local_d` |
|---|---|---|---|---|---|---|---|---|
| Valor | `0x89` | `0x50` (`'P'`) | `0x4E` (`'N'`) | `0x47` (`'G'`) | `0x0D` (`\r`) | `0x0A` (`\n`) | `0x1A` | `0x0A` (`\n`) |

> Observação: os bytes são inicializados **um a um** (`mov byte ptr [...]`), não como uma constante de 64 bits — padrão de código compilado sem tabela estática para a constante.

---

## 4. Passo a passo

1. **Zera o buffer de leitura** — as 9 atribuições `local_c = 0; ... local_5 = 0;` cobrem exatamente os 8 bytes de `-0x0C` a `-0x05` (o compilador gerou stores byte a byte). Isso garante que, se a leitura falhar ou retornar menos de 8 bytes, os bytes restantes permaneçam `0x00`.
2. **Grava a assinatura PNG esperada** nos 8 bytes de `-0x14` a `-0x0D`.
3. **Chama a rotina de leitura** através do ponteiro de função obtido em `*param_1`:
   ```c
   (*(code *)*param_1)(&local_c, 1, 8, param_2);
   ```
   A assinatura `(destino, tamanho_item=1, quantidade=8, stream)` é idêntica à de `fread(ptr, 1, 8, stream)`. (inferência)
4. **Compara** os 8 bytes lidos com a assinatura esperada:
   ```c
   iVar1 = _memcmp(&local_14, &local_c, 8);
   ```
5. **Retorna** `iVar1 == 0` → `true` quando as assinaturas coincidem.

### Detalhe importante de robustez
O **valor de retorno da leitura não é verificado**. A segurança do teste vem do buffer ser pré-zeroado: em caso de EOF/erro/leitura parcial, a comparação falha e a função retorna `false` de forma segura (sem ler memória não inicializada).

---

## 5. Globais / estruturas / offsets

- **Nenhum global é acessado** diretamente nesta função.
- Toda a constante de assinatura é montada na pilha (sem seção `.rdata` referenciada).
- Estruturas envolvidas (inferências):
  - `param_1` → tabela de funções de I/O; **offset `+0x00`** = ponteiro para a rotina de leitura.
  - `param_2` → identificador opaco de stream/arquivo (o formato interno não é visível aqui).
- Chamada externa: `memcmp` (biblioteca CRT).

---

## 6. Chamadas importantes

| Chamada | Papel |
|---|---|
| `(*(code *)*param_1)(&local_c, 1, 8, param_2)` | Leitura de 8 bytes do stream (equivalente a `fread`). **Indireta** — o alvo real só é conhecido em tempo de execução. |
| `_memcmp(&local_14, &local_c, 8)` | Comparação binária da assinatura; retorna `0` se idênticos. |

---

## 7. Observações / limitações

- Não há verificação do tamanho real lido; um stream com menos de 8 bytes resultará em `false` (comportamento desejável para um teste de assinatura).
- A função **não consome** nem repõe o ponteiro do stream — quem a chama provavelmente precisa fazer um `seek` de volta ao início depois, ou a leitura faz parte de um fluxo sequencial de parsing. (inferência)
- O tipo `undefined4 *` de `param_1` sugere que o decompilador não reconheceu a estrutura; poderia ser `void (**)(...)` ou um ponteiro de vtable.

---

## 8. Pseudocódigo limpo

```c
// Assinatura mágica de arquivo PNG: 89 50 4E 47 0D 0A 1A 0A
static const unsigned char PNG_SIGNATURE[8] = {
    0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A
};

// param_1: ponteiro para tabela de funções de I/O (slot 0 = rotina de leitura)  (inferência)
// param_2: handle do stream/arquivo de origem                                   (inferência)
// Retorna: true se o stream começa com a assinatura PNG.
bool IsPNGStream(void **tabela_io, unsigned int stream)
{
    unsigned char lidos[8];
    int resultado;

    // Garante buffer determinístico caso a leitura seja parcial ou falhe
    memset(lidos, 0, sizeof(lidos));

    // Lê 8 bytes: (destino, tamanho_item, quantidade, stream)  ~ fread
    tabela_io[0](lidos, 1, 8, stream);

    // memcmp == 0  <=>  assinaturas idênticas
    resultado = memcmp(PNG_SIGNATURE, lidos, 8);

    return resultado == 0;
}
```