# Relatório de tradução — `FUN_1009ef9c`

## Nome provável
`ASIO_InitOrProbeDriver` (inferência), função de inicialização/sondagem de driver ASIO.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto de áudio (inferência), contendo campos de estado, nome e erro.

## Passo a passo
1. Zera o campo em `param_1 + 4`.
2. Escreve/copía a string `"No ASIO Driver"` para o campo em `param_1 + 8` (via `FUN_10076d50`, provável rotina de cópia/atribuição de string — inferência).
3. Se o global `DAT_1010b6ac` não for nulo:
   1. Chama o método da vtable no offset `+0x0c`, passando `*(param_1 + 0xa4)`.
   2. Se o retorno for diferente de zero:
      - Escreve/copía `"No ASIO Driver Error"` para `param_1 + 0x28`.
      - Chama o método da vtable no offset `+0x10`, passando `param_1 + 8`.
      - Chama o método da vtable no offset `+0x14`, sem argumentos, e armazena o resultado em `param_1 + 4`.
      - Retorna `0`.
   3. Caso contrário:
      - Chama o método da vtable no offset `+0x18`, passando `param_1 + 0x28`.
      - Zera o global `DAT_1010b6ac`.
      - Retorna `0xfffffc18` (`-1000`, inferência numérica).
4. Se o global for nulo, retorna `0xfffffc18`.

## Globais / estruturas (offsets)
- `DAT_1010b6ac`: ponteiro global para objeto/interface de driver ASIO (inferência).
- `param_1 + 0x04`: campo de estado/código de erro (inferência).
- `param_1 + 0x08`: campo de nome/mensagem do driver (inferência).
- `param_1 + 0x28`: campo de mensagem de erro (inferência).
- `param_1 + 0xa4`: campo usado como argumento para o método `+0x0c` (inferência; pode ser índice/handle/configuração).

## Chamadas importantes
- `FUN_10076d50(destino, string)`: provável cópia/atribuição de string (inferência).
- Vtable `DAT_1010b6ac`:
  - offset `+0x0c`: método de sondagem/validação do driver.
  - offset `+0x10`: método relacionado ao nome/mensagem em `param_1 + 8`.
  - offset `+0x14`: método sem argumentos, retorna valor armazenado em `param_1 + 4`.
  - offset `+0x18`: método relacionado à mensagem de erro em `param_1 + 0x28`.

## Pseudocódigo limpo

```c
uint32_t ASIO_InitOrProbeDriver(AudioState *state)
{
    state->field_04 = 0;

    CopyString(state->field_08, "No ASIO Driver");

    if (g_asioDriver != NULL) {
        int result = g_asioDriver->vtbl->method_0c(state->field_a4);

        if (result != 0) {
            CopyString(state->field_28, "No ASIO Driver Error");
            g_asioDriver->vtbl->method_10(state->field_08);
            state->field_04 = g_asioDriver->vtbl->method_14();
            return 0;
        }

        g_asioDriver->vtbl->method_18(state->field_28);
        g_asioDriver = NULL;
    }

    return 0xfffffc18; // -1000 (inferência)
}
```