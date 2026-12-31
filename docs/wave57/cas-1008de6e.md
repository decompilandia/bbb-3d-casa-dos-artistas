# Relatório de tradução — `FUN_1008de6e`

## Nome provável (inferência)

`LockBufferRect` / rotina interna de travamento de buffer/superfície e obtenção de ponteiro de pixels.  
A função parece validar/clipar uma região, tentar travar a superfície associada a um objeto e, em caso de sucesso, devolver o ponteiro de pixels travados e dimensões/coordenadas atualizadas.

## Assinatura inferida

```c
void FUN_1008de6e(
    int        *out_pair,   // EBP+0x08: recebe dois inteiros ao final
    int         a,          // EBP+0x0C: entrada/saída, endereço é passado adiante
    int         b,          // EBP+0x10: valor copiado para out_pair[1]
    int         c,          // EBP+0x14: entrada/saída, endereço é passado adiante
    void       *obj,        // EBP+0x1C: objeto/superfície/buffer; endereço é passado adiante
    uint       *flags,      // EBP+0x20: ponteiro para flags de status
    void       *out_ptr     // EBP+0x24: recebe o ponteiro resultante em caso de sucesso
);
```

> Os tipos exatos dos parâmetros são inferência; os offsets são os observados no decompilado.

## Passo a passo

1. Chama `FUN_10099a6c()`, provavelmente inicialização/contexto da operação.
2. Obtém um ponteiro global/local via `FUN_1009dd1d()` e zera `*ptr = 0`; provável limpeza de estado/erro.
3. Lê `iVar1 = *(int *)(EBP+0x1C)`, ou seja, o objeto passado em `EBP+0x1C`.
4. Chama `uVar5 = FUN_1008dcbd(EBP+0x1C)`, passando o endereço do slot do objeto; pode validar/obter superfície associada.
5. Lê `uVar6 = *(undefined4 *)(iVar1 + 0x0C)`, campo `+0x0C` do objeto.
6. Define `EBP-0x04 = 0`, marcando entrada em bloco protegido/estado de exceção.
7. Chama `FUN_1008e798(EBP-0x30, EBP+0x0C, EBP+0x14, uVar6, uVar5)`, preenchendo a estrutura local em `EBP-0x30`, possivelmente montando/clipando uma região a partir de `a`, `c`, do campo `+0x0C` e da superfície obtida.
8. Chama `uVar6 = FUN_1009da77(EBP-0x30, EBP-0x10, uVar6)`, tentando travar/obter ponteiro para a região; `EBP-0x10` recebe um ponteiro/resultado auxiliar.
9. Define `EBP-0x04 = -1`, encerrando o bloco protegido.
10. Chama `FUN_10025aa0()`, provável limpeza/destrutor de escopo.
11. Chama `cVar3 = FUN_1008fb2e(EBP+0x14)`; se retornar não-zero, seta bit 0 em `*flags` (`*flags |= 1`).
12. Se `*(int *)(EBP-0x10) != EBP-0x30`, ou seja, o resultado auxiliar não aponta para a estrutura local original:
    - obtém novamente o ponteiro global via `FUN_1009dd1d()`;
    - se `*ptr == 0`, considera sucesso e faz `*out_ptr = uVar6`;
    - caso contrário, segue para falha.
13. Se não houve sucesso, seta bit 2 em `*flags` (`*flags |= 2`).
14. Ao final, copia `EBP+0x0C` para `out_pair[0]` e `EBP+0x10` para `out_pair[1]`.
15. Restaura `ExceptionList` a partir de `EBP-0x0C` e retorna.

## Globais e estruturas (offsets)

- `EBP-0x04`: estado do bloco protegido/SEH; recebe `0` na entrada e `-1` na saída.
- `EBP-0x0C`: `ExceptionList` salvo; restaurado antes do retorno.
- `EBP-0x10`: ponteiro/resultado auxiliar local; comparado com `EBP-0x30`.
- `EBP-0x30`: estrutura/buffer local, provavelmente retângulo/região de lock; passada para `FUN_1008e798` e `FUN_1009da77`.
- `EBP+0x08`: ponteiro para par de inteiros de saída (`out_pair`).
- `EBP+0x0C`: slot de inteiro mutável; endereço passado para `FUN_1008e798`; valor final copiado para `out_pair[0]`.
- `EBP+0x10`: inteiro; valor final copiado para `out_pair[1]`.
- `EBP+0x14`: slot de inteiro mutável; endereço passado para `FUN_1008e798` e `FUN_1008fb2e`.
- `EBP+0x1C`: slot contendo ponteiro para objeto; `iVar1 = *slot`; endereço passado para `FUN_1008dcbd`.
- Objeto em `EBP+0x1C`: campo em offset `+0x0C` é lido (`iVar1 + 0x0C`).
- `EBP+0x20`: ponteiro para flags (`uint *flags`); bits usados:
  - bit 0 (`*flags |= 1`): condição de `FUN_1008fb2e(EBP+0x14)` verdadeira.
  - bit 2 (`*flags |= 2`): falha no travamento/validação.
- `EBP+0x24`: ponteiro de saída (`void *out_ptr`); recebe `uVar6` em caso de sucesso.

## Chamadas importantes

- `FUN_10099a6c()`: inicialização/contexto.
- `FUN_1009dd1d()`: obtém ponteiro global/estado; usado para zerar e testar erro.
- `FUN_1008dcbd(EBP+0x1C)`: obtém/valida superfície ou recurso associado ao objeto.
- `FUN_1008e798(EBP-0x30, EBP+0x0C, EBP+0x14, uVar6, uVar5)`: monta/clipa região local.
- `FUN_1009da77(EBP-0x30, EBP-0x10, uVar6)`: tenta travar/obter ponteiro da região.
- `FUN_10025aa0()`: limpeza de escopo.
- `FUN_1008fb2e(EBP+0x14)`: teste auxiliar; influencia bit 0 das flags.

## Pseudocódigo limpo

```c
void FUN_1008de6e(
    int   *out_pair,
    int    a,
    int    b,
    int    c,
    void  *obj,
    uint  *flags,
    void  *out_ptr
) {
    void *state;
    int   protected_state = 0;
    int   aux = 0;          // EBP-0x10
    char  rect[...];        // EBP-0x30

    FUN_10099a6c();

    state = FUN_1009dd1d();
    *state = 0;

    {
        void *surface_or_resource = *(void **)((char *)obj); // iVar1 = *obj_slot
       