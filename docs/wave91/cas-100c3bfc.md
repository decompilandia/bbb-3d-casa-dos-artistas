# Relatório de tradução — `FUN_100c3bfc`

## Nome provável
`ObterEntradaDeUnidade` / `GetDriveEntry` (inferência): rotina que localiza ou inicializa uma entrada em uma tabela de 26 unidades (provavelmente unidades de CD/drive), a partir de uma letra de unidade.

## Assinatura
```c
undefined4 *FUN_100c3bfc(char param_1);
```

## Parâmetros
- `param_1`: letra da unidade ou `'\0'`.
  - Se for `'\0'`, usa a unidade padrão/global `DAT_10137a8c`.
  - Se for minúscula (`'a'`..`'z'`), converte para maiúscula.
  - Depois converte para índice `0..25` subtraindo `'A'`.

## Retorno
- Ponteiro para uma entrada da tabela (`undefined4 *`), em caso de sucesso.
- `NULL` (`0`) em caso de falha, com código de erro gravado em `DAT_101337d8`.

## Passo a passo
1. Verifica um flag/byte em `PTR_DAT_1011b8c4[0x20]`.
   - Se for zero, grava `DAT_101337d8 = 2` e retorna `NULL`.
2. Se `param_1 == '\0'`, usa `cVar2 = DAT_10137a8c`.
3. Caso contrário:
   - Converte minúscula para maiúscula, se necessário.
   - Calcula `cVar2 = param_1 - 'A'`.
4. Valida `cVar2`:
   - Se for menor que `0` ou maior que `25`, grava `DAT_101337d8 = 0x0E` e retorna `NULL`.
5. Calcula o ponteiro da entrada:
   - `puVar3 = &DAT_101337e8 + cVar2 * 0xA4` (aritmética de `undefined4 *`, portanto passo efetivo de `0x290` bytes).
6. Se o campo em `(&DAT_101337ec)[cVar2 * 0xA4]` for diferente de `-1`, a entrada já está pronta; retorna `puVar3`.
7. Caso contrário, chama `FUN_100c40aa(puVar3)` para inicializar/abrir a unidade.
8. Se essa chamada retornar diferente de zero:
   - Se `cVar2 != 0`, retorna `puVar3`.
   - Se `cVar2 == 0`, retorna a entrada correspondente a `_DAT_10137a8c` (mesmo endereço de `DAT_10137a8c`, lido como inteiro).
9. Se a inicialização falhar, grava `DAT_101337d8 = 0x13` e retorna `NULL`.

## Globais / estruturas (offsets literais)
- `PTR_DAT_1011b8c4`: ponteiro para estrutura/objeto; acesso a `[0x20]`.
- `DAT_101337d8`: código de erro global.
  - `2`: falha na verificação inicial.
  - `0x0E` (14): letra de unidade inválida.
  - `0x13` (19): falha na inicialização da unidade.
- `DAT_10137a8c`: unidade padrão/global, lida como `char`.
- `_DAT_10137a8c`: mesmo endereço de `DAT_10137a8c`, mas lido como inteiro para multiplicação (inferência de sobreposição de símbolos).
- `DAT_101337e8`: base da tabela de entradas.
- `DAT_101337ec`: campo no offset `+4` bytes da entrada (`+1` elemento `undefined4`), usado como status/handle; valor `-1` indica não inicializado.
- Tabela: 26 entradas, índice `0..25`.
- Passo entre entradas no código: `0xA4` elementos `undefined4`, equivalente a `0x290` bytes (inferência).

## Chamadas importantes
- `FUN_100c40aa(puVar3)`: provável inicialização/abertura/montagem da unidade (inferência). Retorna `char`/booleano.

## Pseudocódigo limpo
```c
undefined4 *ObterEntradaDeUnidade(char letra)
{
    if (PTR_DAT_1011b8c4[0x20] == '\0') {
        DAT_101337d8 = 2;
        return NULL;
    }

    if (letra == '\0') {
        cVar2 = DAT_10137a8c;
    } else {
        if (letra > '`' && letra < '{') {
            letra -= 0x20; // minúscula -> maiúscula
        }
        cVar2 = letra - 'A';
    }

    if (cVar2 < 0 || cVar2 > 25) {
        DAT_101337d8 = 0x0E;
        return NULL;
    }

    puVar3 = &DAT_101337e8 + cVar2 * 0xA4;

    if (((int *)(&DAT_101337ec))[cVar2 * 0xA4] != -1) {
        return puVar3;
    }

    if (FUN_100c40aa(puVar3) != 0) {
        if (cVar2 != 0) {
            return puVar3;
        }
        return &DAT_101337e8 + _DAT_10137a8c * 0xA4;
    }

    DAT_101337d8 = 0x13;
    return NULL;
}
```