# Relatório de tradução da função `FUN_100cc19d`

## Nome provável (inferência)

`ReadDataFile` / `LerDadosDeArquivo` — rotina de leitura/acesso a dados de arquivo com suporte a dois backends: backend direto (modo 1) e backend de arquivo empacotado/arquivo (modo 2). A função parece atuar como despachante entre um sistema de arquivos normal e um sistema de pacote/arquivo compactado.

## Assinatura observada

```c
size_t FUN_100cc19d(
    undefined4 param_1,   // contexto/identificador de origem ou destino; inferência
    uint       param_2,   // flags; bit 0x400 indica modo "nome/string/metadado"
    undefined4 param_3,   // ponteiro/offset/nome dependente do backend; inferência
    int        param_4,   // tamanho/quantidade ou índice; inferência
    char      *param_5,   // buffer de saída
    size_t     param_6,   // capacidade do buffer de saída
    int        param_7     // handle de arquivo/pacote; 0 => usa handle padrão
);
```

Retorno: `size_t` — quantidade lida/encontrada, ou `0` em falha.

## Parâmetros (inferência)

| Parâmetro | Uso observado | Interpretação provável |
|---|---|---|
| `param_1` | repassado ao backend; usado em chamadas de leitura | contexto, handle de leitura ou identificador de origem |
| `param_2` | repassado ao backend; testado com `param_2 & 0x400` | flags de operação; `0x400` força cópia de string/metadado para `param_5` |
| `param_3` | usado em `FUN_100cc3a6` e no backend de pacote | nome, caminho, offset ou identificador interno |
| `param_4` | se `> 0`, é transformado por `FUN_100cc3a6`; repassado ao backend | tamanho, índice ou quantidade associada a `param_3` |
| `param_5` | buffer de saída; usado em `_strncpy` | destino para dados ou string lida |
| `param_6` | capacidade do buffer; clampada a `sVar2` no modo string | tamanho máximo de saída |
| `param_7` | handle de pacote/arquivo; se `0`, usa `DAT_100fe7f8` | handle de arquivo/pacote padrão ou explícito |

## Globais e estruturas relevantes (offsets/inferência)

| Símbodo | Tipo provável | Papel |
|---|---|---|
| `DAT_1011e8e4` | `int` | modo de backend: `0` não inicializado, `1` modo direto, `2` modo pacote |
| `DAT_100fe7f8` | `int`/handle | handle padrão de pacote/arquivo usado quando `param_7 == 0` |
| `DAT_100d116c` | ponteiro de função | backend modo 1 / inicializador modo 1 |
| `DAT_100d1168` | ponteiro de função | inicializador modo 2 e leitor modo 2 |
| `DAT_100d1140` | ponteiro de função | localizador/abridor de entrada no pacote |
| `DAT_100d10f4` | ponteiro de função | leitor/transferidor final no modo pacote |
| `DAT_100d2628` | string/dado | possível caminho, marcador ou recurso usado na inicialização |
| `FUN_100cc3a6` | função auxiliar | normaliza/converte `param_3`/`param_4` antes do uso |
| `FUN_10084310` | função auxiliar | limpeza/redefinição de estado, chamada em blocos `try` |
| `aiStack_5c[4]` | buffer/struct local de 16 bytes | metadados ou descritor temporário de entrada |
| `uStack_94` | buffer local | área de saída para nome/string/metadado lido |
| `uStack_90`, `uStack_84`, `uStack_80`, `uStack_64`, `uStack_60` | locais de pilha | argumentos/estado temporários de chamadas indiretas |
| `puStack_8c`, `puStack_6c` | ponteiros locais | ponteiros para `aiStack_5c` ou buffers |
| `iStack_88`, `iStack_7c`, `iStack_70`, `iStack_68` | inteiros locais | handles/resultados temporários |
| `uStack_78`, `uStack_74` | locais | parâmetros temporários (`0x220`, `param_3`, etc.) |

## Passo a passo da função

1. Configura tratamento de exceção (SEH) e define `local_8 = -1`.
2. Se `DAT_1011e8e4 == 0`, inicializa o backend:
   - Tenta o backend modo 1 chamando `DAT_100d116c`.
   - Se retornar diferente de zero, define `DAT_1011e8e4 = 1`.
   - Caso contrário, tenta o backend modo 2 chamando `DAT_100d1168`.
   - Se retornar diferente de zero, define `DAT_1011e8e4 = 2`.
   - Se nenhum disponível, restaura contexto SEH e retorna `0`.
3. Se `param_4 > 0`:
   - Prepara estado local com `param_4`, `param_3` e endereço de retorno.
   - Chama `FUN_100cc3a6()` e substitui `param_4` pelo resultado.
   - Isso sugere normalização de um nome/índice/tamanho antes do acesso.
4. Se `DAT_1011e8e4 == 1`:
   - Repassa a operação diretamente ao backend modo 1 com os parâmetros da função.
   - Retorna o resultado desse backend.
5. Se `DAT_1011e8e4 == 2`:
   - Se `param_7 == 0`, usa `DAT_100fe7f8` como handle padrão.
   - Primeira chamada a `DAT_100d1140` localiza/abre uma entrada usando handle, `0x220`, `param_3`, `param_4` e zeros adicionais.
   - Se retornar zero, falha: retorna `0`.
   - Entra em bloco protegido (`local_8 = 0`), chama `FUN_10084310()` e sai do bloco.
   - Segunda chamada a `DAT_100d1140` usa o resultado anterior e `aiStack_5c` como descritor temporário; se zero, falha.
   - Chama `DAT_100d1168` com handle/identificador, descritor, `param_1`, `param_2` e variáveis temporárias; retorna `sVar2`.
   - Se `sVar2 == 0`, falha.
   - Entra novamente em bloco protegido, chama `FUN_10084310()`.
   - Revalida/reexecuta `DAT_100d1168(param_1, param_2, aiStack_5c, iVar1, &uStack_94, sVar2)`; se falhar, retorna `0`.
   - Se `param_2 & 0x400`:
     - Se `param_6 != 0`:
       - Se `sVar2 <= param_6`, ajusta `param_6 = sVar2`.
       - Copia até `param_6` bytes de `uStack_94` para `param_5` com `_strncpy`.
     - Retorna `sVar2`.
   - Caso contrário:
     - Se `param_6 == 0`, zera `param_5` e `param_6`.
     - Chama `DAT_100d10f4(param_7, 1, &uStack_94, sVar2, param_5, param_6)`.
     - Se retornar diferente de zero, retorna esse valor.
6. Se nenhum caminho retornou sucesso, restaura SEH e retorna `0`.

## Chamadas importantes

| Chamada | Papel provável |
|---|---|
| `DAT_100d116c` | inicialização/backend direto |
| `DAT_100d1168` | inicialização modo pacote e leitura de metadado/dado |
| `DAT_100d1140` | abertura/localização de entrada no pacote |
| `DAT_100d10f4` | transferência final de dados no modo pacote |
| `FUN_100cc3a6` | normalização de `param_3`/`param_4` |
| `FUN_10084310` | limpeza/auxiliar de estado |
| `_strncpy` | cópia de string/metadado para `param_5` |

## Pseudocódigo limpo

```c
size_t ReadDataFile(
    void   *ctxOrSrc,      // param_1
    uint    flags,         // param_2
    void   *nameOrOffset,  // param_3
    int     countOrIndex,  // param_4
    char   *outBuf,        // param_5
    size_t  outCap,        // param_6
    int     fileOrPackHandle // param_7
) {
    // SEH omitido para clareza

    if (g_backendMode == 0) {
        if (Backend1_InitOrProbe() != 0) {
            g_backendMode = 1;
        } else if (Backend2_InitOrProbe() != 0) {
            g_backendMode = 2;
        } else {
            return 0;
        }
    }

    if (countOrIndex > 0) {
        // Inferência: normaliza nome/índice/tamanho antes do acesso.
        countOrIndex = Helper_Normalize(nameOrOffset, countOrIndex);
    }

    if (g_backendMode == 1) {
        return Backend1_Read(
            ctxOrSrc, flags, nameOrOffset, countOrIndex,
            outBuf, outCap
        );
    }

    if (g_backendMode == 2) {
        int handle = fileOrPackHandle;
        if (handle == 0) {
            handle = g_defaultPackHandle;
        }

        int entry = Backend2_OpenEntry(
            handle, 0x220, nameOrOffset, countOrIndex, 0, 0
        );
        if (entry == 0) return 0;

        Helper_CleanupOrReset();
        // Inferência: segundo acesso para preparar metadados.
        int ok = Backend2_OpenEntry(
            entry, tempDesc, handle, 0x220, nameOrOffset, countOrIndex, 0, 0
        );
        if (!ok) return 0;

        size_t size = Backend2_ReadMeta(
            entry, tempDesc, ctxOrSrc, flags, &tempName, &tempSize
        );
        if (size == 0) return 0;

        Helper_CleanupOrReset();
        ok = Backend2_ReadMeta(
            ctxOrSrc, flags, tempDesc, entry, &tempName, size
        );
        if (!ok) return 0;

        if (flags & 0x400) {
            // Modo metadado/string.
            if (outCap != 0) {
                if (size <= (size_t)outCap) {
                    outCap = size;
                }
                strncpy(outBuf, (char *)&tempName, outCap);
            }
            return size;
        }

        if (outCap == 0) {
            outBuf = NULL;
            outCap = 0;
        }

        size_t result = Backend2_Transfer(
            handle, 1, &tempName, size, outBuf, outCap
        );
        if (result != 0) return result;
    }

    return 0;
}
```

## Observações finais (inferências)

- A distinção entre modo 1 e modo 2 é inferida a partir de `DAT_1011e8e4`.
- Os nomes semânticos dos parâmetros são inferidos pelo uso: `param_2 & 0x400`, `param_5`/`param_6`, e `param_7` como handle padrão.
- As chamadas indiretas têm protótipos não recuperados; seus argumentos foram reconstruídos a partir da ordem dos slots de pilha.
- `FUN_100cc3a6` e `FUN_10084310` não tiveram seus corpos analisados; seus papéis são inferidos pelo contexto.