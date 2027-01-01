# Relatório de tradução — `FUN_100d0ae6`

## Nome provável
`FUN_100d0ae6` — provável wrapper de carregamento/abertura de recurso de áudio no FMOD 3.72 (inferência), possivelmente relacionado a sample/stream, dada a string de origem `F:\dev\fmodsrc372win\src\fsound\...`.

## Assinatura observada
```c
bool FUN_100d0ae6(undefined4 param_1,
                  undefined4 param_2,
                  undefined4 param_3)
```
Há também um 4º argumento de pilha visível como `in_stack_0000009c`, provavelmente `param_4` (inferência).

## Parâmetros
- `param_1`: passado diretamente à função indireta `DAT_10100394`.
- `param_2`: não aparece no corpo visível; pode ser argumento não utilizado, parâmetro reservado ou artefato de decompilação (inferência).
- `param_3`: armazenado no campo `+0x04` da estrutura local.
- `in_stack_0000009c` / provável `param_4`: seu endereço é usado como origem de cópia de 4 bytes para um buffer temporário.

## Retorno
- `true` se a chamada indireta retornar `0`.
- `false` caso contrário.

## Passo a passo
1. Inicializa `local_10 = 0`.
2. Monta uma estrutura de 24 bytes (`0x18`) em `&local_1c`:
   - `+0x00`: `0x18`
   - `+0x04`: `param_3`
   - `+0x08`: `1`
   - `+0x0C`: `0`
   - `+0x10`: `4`
   - `+0x14`: ponteiro para buffer temporário
3. Aloca 4 bytes via `FUN_100d244c(0, 4, "F:\\dev\\fmodsrc372win\\src\\fsound\\...", 0x8a)`.
4. Copia 4 bytes de `&in_stack_0000009c` para o buffer alocado via `FUN_10099c40`.
5. Chama `(*DAT_10100394)(param_1, &local_1c, 0)`.
6. Libera o buffer via `FUN_100d2588(0, local_8, "F:\\dev\\fmodsrc372win\\src\\fsound\\...", 0x96)`.
7. Retorna `iVar1 == 0`.

## Globais / estruturas / offsets
- `DAT_10100394`: ponteiro global de função, chamado com `(param_1, &local_1c, 0)`.
- Estrutura local de 24 bytes (`0x18`), apontada por `&local_1c`:
  - offset `+0x00`: `local_1c = 0x18`
  - offset `+0x04`: `local_18 = param_3`
  - offset `+0x08`: `local_14 = 1`
  - offset `+0x0C`: `local_10 = 0`
  - offset `+0x10`: `local_c = 4`
  - offset `+0x14`: `local_8` = ponteiro para buffer temporário de 4 bytes
- `FUN_100d244c`: provável alocador de memória (inferência).
- `FUN_10099c40`: provável cópia de memória de 4 bytes (inferência).
- `FUN_100d2588`: provável liberador de memória (inferência).
- String de origem: `F:\dev\fmodsrc372win\src\fsound\...`
- Linhas de origem: `0x8a` (138) na alocação e `0x96` (150) na liberação.

## Chamadas importantes
- `FUN_100d244c(0, 4, arquivo, 0x8a)` — aloca 4 bytes.
- `FUN_10099c40(local_8, &in_stack_0000009c, 4)` — copia 4 bytes.
- `(*DAT_10100394)(param_1, &local_1c, 0)` — chamada principal.
- `FUN_100d2588(0, local_8, arquivo, 0x96)` — libera o buffer.

## Pseudocódigo limpo
```c
bool FUN_100d0ae6(u32 param_1,
                   u32 param_2,          // não referenciado no corpo visível
                   u32 param_3,
                   u32 param_4_stack)    // in_stack_0000009c
{
    struct {
        u32 size_or_const;   // +0x00 = 0x18
        u32 field_4;         // +0x04 = param_3
        u32 field_8;         // +0x08 = 1
        u32 field_C;         // +0x0C = 0
        u32 field_10;        // +0x10 = 4
        void *field_14;      // +0x14 = buffer temporário
    } info;

    info.size_or_const = 0x18;
    info.field_4       = param_3;
    info.field_8       = 1;
    info.field_C       = 0;
    info.field_10      = 4;

    void *temp = alloc_4_bytes();                 // FUN_100d244c
    copy_4_bytes(temp, &param_4_stack);           // FUN_10099c40
    info.field_14 = temp;

    int result = DAT_10100394(param_1, &info, 0);

    free(temp);                                   // FUN_100d2588

    return result == 0;
}
```