# Relatório de decompilação — `FUN_1001dac4`

## Nome provável (inferência)
`Hex$` / conversão de inteiro para string hexadecimal de 8 dígitos, retornando objeto string do runtime Blitz3D.

## Parâmetros
- **1º parâmetro (inferência):** `int value` — inteiro de 32 bits recebido em `[EBP+8]`.
- **Retorno:** ponteiro/objeto string (`undefined4`), ou `0` em caso de falha de alocação.

## Passo a passo
1. Chama `FUN_1007622c()` (função auxiliar não identificada; inferência: preparação de frame/SEH ou helper de runtime).
2. Executa 8 iterações, de `i = 7` até `i = 0`:
   - extrai o nibble baixo de `value` (`value & 0xF`);
   - converte o nibble para caractere hexadecimal:
     - se `0..9`: `'0' + nibble`;
     - se `10..15`: `'7' + nibble` (resultando em `A..F`);
   - desloca `value` 4 bits à direita;
   - armazena o caractere no buffer local na posição `i`.
3. Termina o buffer local com `'\0'` em `[EBP-0x10]`.
4. Aloca um objeto/bloco de `0x18` (24) bytes via `FUN_10003eea(0x18)`.
5. Armazena o ponteiro alocado em `[EBP+8]` e define `[EBP-4] = 0`.
6. Se a alocação falhar, retorna `0`.
7. Caso contrário, chama `FUN_10003fd6(buffer)` e retorna seu resultado.
8. Restaura `ExceptionList` a partir de `[EBP-0xC]`.

## Globais / estruturas / offsets
- `[EBP+8]`: parâmetro de entrada inteiro; depois reutilizado para armazenar ponteiro alocado.
- `[EBP-0x18]` até `[EBP-0x11]`: buffer local de 8 caracteres hexadecimais.
- `[EBP-0x10]`: terminador nulo do buffer.
- `[EBP-4]`: campo local usado como nível/estado de tratamento de exceção (inferência: trylevel MSVC).
- `[EBP-0xC]`: valor anterior de `ExceptionList`, restaurado no epílogo.
- `ExceptionList`: cadeia de tratamento de exceções (SEH), restaurada ao final.
- Objeto alocado: tamanho `0x18` bytes (inferência: objeto string ou estrutura auxiliar do runtime).

## Chamadas importantes
- `FUN_1007622c()`: chamada inicial não identificada; inferência: setup de frame/SEH ou helper.
- `FUN_10003eea(0x18)`: alocação de 24 bytes; inferência: alocador do runtime.
- `FUN_10003fd6(buffer)`: criação/conversão de string a partir do buffer C; inferência: factory de string Blitz.
- Restauração de `ExceptionList`: epílogo padrão de SEH.

## Pseudocódigo limpo
```c
void* FUN_1001dac4(int value)
{
    char buf[9];

    FUN_1007622c();

    for (int i = 7; i >= 0; i--) {
        unsigned int nibble = value & 0x0F;
        char c = (char)(nibble + 0x30);

        if (nibble + 0x30 > 0x39) {
            c = (char)(nibble + '7');
        }

        value >>= 4;
        buf[i] = c;
    }

    buf[8] = '\0';

    void* allocated = FUN_10003eea(0x18);
    /* [EBP+8] = allocated; [EBP-4] = 0; */

    if (allocated == NULL) {
        return NULL;
    }

    return FUN_10003fd6(buf);
}
```