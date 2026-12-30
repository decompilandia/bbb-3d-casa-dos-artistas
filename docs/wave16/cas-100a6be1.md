# Relatório de função decompilada

## Nome provável
`GetBuiltinTypeInfoString` (inferência) — consulta de metadados/texto associado a um tipo/classe embutida.

## Assinatura provável
```c
int GetBuiltinTypeInfoString(uint typeId, int fieldId, char *outBuffer, int bufferSize);
```

- `typeId` (`param_1`): chave de busca na tabela embutida.
- `fieldId` (`param_2`): seletor do campo/string desejado.
- `outBuffer` (`param_3`): buffer de saída.
- `bufferSize` (`param_4`): tamanho do buffer de saída.
- Retorno: `1` se copiou com sucesso; caso contrário, retorna o resultado da função fallback.

## Passo a passo
1. Inicializa busca binária com `lo = 0` e `hi = 0x1a` (26), portanto a tabela tem 27 entradas.
2. Calcula `mid = (lo + hi) / 2`.
3. Lê a chave `uint` no início da entrada: `table[mid].key` em `0x10116d60 + mid * 0x2c`.
4. Se `typeId == key`:
   - Seleciona a fonte conforme `fieldId`:
     - `1`: string embutida no offset `+4`
     - `3`: string embutida no offset `+16`
     - `7`: string embutida no offset `+24`
     - `0xb`: string embutida no offset `+28`
     - `0x1001`: ponteiro de string no offset `+12`
     - `0x1002`: ponteiro de string no offset `+20`
     - `0x1004`: string embutida no offset `+36`
   - Se a fonte for não nula e `bufferSize > 0`:
     - copia até `bufferSize - 1` caracteres com `strncpy`;
     - termina a string com `'\0'`;
     - retorna `1`.
   - Caso contrário, encerra a busca sem sucesso.
5. Se `typeId < key`, ajusta `hi = mid - 1`; senão ajusta `lo = mid + 1`.
6. Repete enquanto `lo <= hi`.
7. Se não encontrou ou não conseguiu copiar, chama a função apontada por `DAT_101001f8` com os mesmos parâmetros e retorna seu resultado.

## Globais / estruturas
- Tabela em `0x10116d60`, entradas de `0x2c` (44) bytes.
- Estrutura inferida por entrada:
  - `+0x00`: `uint key` — chave pesquisada.
  - `+0x04`: `char[]` — fonte para `fieldId == 1`.
  - `+0x0c`: `char *` — fonte para `fieldId == 0x1001`.
  - `+0x10`: `char[]` — fonte para `fieldId == 3`.
  - `+0x14`: `char *` — fonte para `fieldId == 0x1002`.
  - `+0x18`: `char[]` — fonte para `fieldId == 7`.
  - `+0x1c`: `char[]` — fonte para `fieldId == 0xb`.
  - `+0x24`: `char[]` — fonte para `fieldId == 0x1004`.
- `DAT_101001f8`: ponteiro de função fallback, provavelmente implementação dinâmica/genérica de consulta de metadados (inferência).

## Chamadas importantes
- `strncpy`: cópia segura limitada do texto selecionado.
- `(*DAT_101001f8)(...)`: fallback quando a tabela embutida não resolve a consulta.

## Pseudocódigo limpo
```c
int GetBuiltinTypeInfoString(uint typeId, int fieldId, char *outBuffer, int bufferSize)
{
    int lo = 0;
    int hi = 26;

    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        uint key = *(uint *)(0x10116d60 + mid * 0x2c);

        if (typeId == key) {
            char *source = NULL;

            switch (fieldId) {
                case 1:      source = (char *)(0x10116d64 + mid * 0x2c); break;
                case 3:      source = (char *)(0x10116d70 + mid * 0x2c); break;
                case 7:      source = (char *)(0x10116d78 + mid * 0x2c); break;
                case 0xb:    source = (char *)(0x10116d7c + mid * 0x2c); break;
                case 0x1001: source = *(char **)(0x10116d6c + mid * 0x2c); break;
                case 0x1002: source = *(char **)(0x10116d74 + mid * 0x2c); break;
                case 0x1004: source = (char *)(0x10116d84 + mid * 0x2c); break;
                default:     break;
            }

            if (source != NULL && bufferSize > 0) {
                strncpy(outBuffer, source, bufferSize - 1);
                outBuffer[bufferSize - 1] = '\0';
                return 1;
            }

            break;
        }

        if (typeId < key)
            hi = mid - 1;
        else
            lo = mid + 1;
    }

    return (*DAT_101001f8)(typeId, fieldId, outBuffer, bufferSize);
}
```