# Relatório de função decompilada

## Nome provável
`FUN_100cabf3` — tokenizador estilo `strtok` (inferência): divide uma string em tokens usando um conjunto de delimitadores e mantém um cursor interno para chamadas sucessivas.

## Assinatura observada
```c
uint FUN_100cabf3(byte *param_1, byte *param_2)
```

## Parâmetros
- `param_1`: ponteiro para a string a tokenizar. Se for `NULL`, a função continua a partir do cursor salvo no estado global/contexto (inferência).
- `param_2`: ponteiro para string terminada em `NUL` contendo os caracteres delimitadores.

## Retorno
- Ponteiro (`uint` usado como ponteiro) para o próximo token encontrado.
- `0`/`NULL` quando não há mais token não vazio.

## Passo a passo
1. Obtém um ponteiro de contexto/estado via `FUN_1007b774()` (`iVar2`).
2. Zera um bitmap local de 32 bytes (`local_24`), representando 256 bits, um para cada possível byte.
3. Percorre `param_2` até o `NUL` e marca no bitmap cada caractere delimitador.
4. Se `param_1 == NULL`, substitui `param_1` pelo cursor salvo em `*(iVar2 + 0x18)`.
5. Avança `param_1` enquanto o caractere atual for delimitador, atualizando o início do token.
6. A partir do início do token, percorre a string:
   - Se encontrar `NUL`, salva o cursor no estado global e retorna o início do token se ele for diferente da posição atual; caso contrário retorna `0`.
   - Se encontrar um delimitador, escreve `NUL` no lugar, avança o cursor, salva o cursor no estado global e retorna o início do token.
   - Caso contrário, avança para o próximo caractere.

## Globais / estruturas / offsets
- `iVar2 = FUN_1007b774()` — provável obtém contexto/estado atual (inferência).
- `*(iVar2 + 0x18)` — cursor `byte *` persistente usado entre chamadas, quando `param_1 == NULL` (inferência).
- `local_24[32]` — bitmap local de delimitadores, 256 bits; índice `caractere >> 3`, bit `caractere & 7`.

## Chamadas importantes
- `FUN_1007b774()` — obtém o contexto/estado que contém o cursor em offset `+0x18` (inferência).

## Observações
- A função modifica a string de entrada, substituindo delimitadores por `NUL`.
- `param_2` é lido, mas não modificado.
- O retorno usa a expressão `-(uint)(param_1 != pbVar4) & (uint)param_1`, equivalente a retornar `param_1` se houver token não vazio e `0` caso contrário.

## Pseudocódigo limpo
```c
uint tokenizar(byte *str, byte *delimitadores)
{
    void *ctx = FUN_1007b774();
    unsigned char ehDelimitador[32] = {0};

    for (byte *d = delimitadores; *d != 0; ++d) {
        ehDelimitador[*d >> 3] |= (unsigned char)(1 << (*d & 7));
    }

    if (str == NULL) {
        str = *(byte **)((char *)ctx + 0x18);
    }

    byte *inicioToken = str;

    /* Ignora delimitadores iniciais */
    while (*str != 0 &&
           (ehDelimitador[*str >> 3] & (unsigned char)(1 << (*str & 7))) != 0) {
        ++str;
        inicioToken = str;
    }

    byte *p = inicioToken;

    while (1) {
        byte c = *p;

        if (c == 0) {
            *(byte **)((char *)ctx + 0x18) = p;
            return (inicioToken != p) ? (uint)inicioToken : 0;
        }

        if ((ehDelimitador[c >> 3] & (unsigned char)(1 << (c & 7))) != 0) {
            *p = 0;
            ++p;
            *(byte **)((char *)ctx + 0x18) = p;
            return (uint)inicioToken;
        }

        ++p;
    }
}
```