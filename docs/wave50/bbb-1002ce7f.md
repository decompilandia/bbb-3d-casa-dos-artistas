# Relatório de tradução — `FUN_1002ce7f`

## Nome provável
`Mouse_Update` / `AtualizarMouse` (inferência): atualiza estado de mouse DirectInput (posição, roda e botões).

## Assinatura provável
```c
void __fastcall Mouse_Update(MouseDevice *self); // param_1
```

## Parâmetros
- `param_1` / `self`: ponteiro para objeto/estrutura de dispositivo de mouse.

## Passo a passo
1. Verifica o flag de ativação em `self + 0x60c`.
   - Se for zero, chama `FUN_1001fd54()` e retorna (inferência: desativa/reset do mouse).
2. Caso ativo, obtém o dispositivo DirectInput em `self + 0x614` e chama o método da vtable no offset `0x24`, equivalente a `GetDeviceState`, com tamanho `0x10` (16 bytes) e destino `&state`.
   - `0x10` corresponde ao tamanho de `DIMOUSESTATE`.
3. Se `GetDeviceState` retornar sucesso (`iVar1 >= 0`):
   - Verifica se `*(int *)(*(int *)(self + 0x610) + 0x10)` é diferente de zero (inferência: janela/alvo válido ou mouse capturado).
   - Se válido:
     - Converte para inteiro a nova posição X, provavelmente `self->x + state.lX`.
     - Converte para inteiro a nova posição Y, provavelmente `self->y + state.lY`.
     - Limita X ao intervalo `[0, limiteX - 1]`, usando `FUN_10026f2b()` como limite (inferência: largura/área máxima).
     - Limita Y ao intervalo `[0, limiteY - 1]`, usando `FUN_10026f36()` como limite (inferência: altura/área máxima).
     - Grava `self->x = X` em `self + 4`.
     - Grava `self->y = Y` em `self + 8`.
     - Acumula a roda do mouse: `self->wheel += state.lZ`, em `self + 0x0c`.
   - Atualiza os botões 1 a 3:
     - Para `i = 1..3`, chama `FUN_1002d9b4(i, state.rgbButtons[i-1] >> 7)`.
     - O bit 7 indica se o botão está pressionado.

## Globais / estruturas e offsets
- `self + 0x60c`: `char` flag de ativação do mouse.
- `self + 0x610`: ponteiro para objeto auxiliar; `+0x10` desse objeto é verificado como condição de atualização de posição.
- `self + 0x614`: ponteiro para dispositivo DirectInput (`IDirectInputDevice8`); vtable `+0x24` = `GetDeviceState`.
- `self + 0x04`: `float` posição X do mouse.
- `self + 0x08`: `float` posição Y do mouse.
- `self + 0x0c`: `float` acumulador da roda do mouse.
- Estrutura local `DIMOUSESTATE` (16 bytes):
  - offset `0`: `LONG lX` (`local_1c`)
  - offset `4`: `LONG lY`
  - offset `8`: `LONG lZ` (`local_14`)
  - offset `12`: `BYTE rgbButtons[4]` (`local_10`)

## Chamadas importantes
- `FUN_1001fd54()`: provável reset/desativação do mouse quando inativo (inferência).
- `GetDeviceState` via vtable `+0x24`: lê estado atual do mouse.
- `__ftol()`: converte valor de ponto flutuante da FPU para inteiro (provável `x + lX`, `y + lY`).
- `FUN_10026f2b()`: limite horizontal usado no clamp (inferência: largura máxima).
- `FUN_10026f36()`: limite vertical usado no clamp (inferência: altura máxima).
- `FUN_1002d9b4(button, pressed)`: atualiza estado de botão do mouse.

## Pseudocódigo limpo
```c
void Mouse_Update(MouseDevice *self)
{
    if (!self->active) {                 // self + 0x60c
        ResetMouse();                    // FUN_1001fd54, inferência
        return;
    }

    DIMOUSESTATE state;
    HRESULT hr = self->dinputDevice->GetDeviceState(sizeof(state), &state); // self + 0x614

    if (hr >= 0) {
        if (*(int *)(*(int *)(self + 0x610) + 0x10) != 0) {
            int newX = (int)(self->x + state.lX);   // inferência da operação FPU
            int newY = (int)(self->y + state.lY);   // inferência da operação FPU

            if (newX < 0)
                newX = 0;
            else if (newX >= GetMouseLimitX())      // FUN_10026f2b, inferência
                newX = GetMouseLimitX() - 1;

            if (newY < 0)
                newY = 0;
            else if (newY >= GetMouseLimitY())      // FUN_10026f36, inferência
                newY = GetMouseLimitY() - 1;

            self->x = (float)newX;                  // self + 0x04
            self->y = (float)newY;                  // self + 0x08
            self->wheel += (float)state.lZ;         // self + 0x0c
        }

        for (int button = 1; button < 4; button++) {
            UpdateMouseButton(button, state.rgbButtons[button - 1] >> 7); // FUN_1002d9b4
        }
    }
}
```