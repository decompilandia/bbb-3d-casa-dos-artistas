# Relatório de tradução — `FUN_1002ccab`

## Nome provável
`ProcessarDadosBufferizadosDoDispositivo` (inferência), possivelmente leitura de eventos buffered de um dispositivo DirectInput.

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto de dispositivo de entrada (inferência), recebido em `ECX` por `__fastcall`.

## Passo a passo
1. Verifica o byte em `param_1 + 0x60c`.
2. Se esse byte for `'\0'`, chama `FUN_1001fd54()` e retorna.
3. Caso contrário, inicializa contador `iVar2 = 0` e `local_8 = 0x20` (32 entradas).
4. Obtém o ponteiro do dispositivo em `*(int **)(param_1 + 0x614)`.
5. Chama o método da vtable no offset `+0x28` desse dispositivo, passando:
   - o próprio dispositivo;
   - `0x10` como tamanho de cada entrada;
   - `&local_208` como buffer de saída;
   - `&local_8` como quantidade de entradas de entrada/saída;
   - `0` como flags.
6. Se o retorno for `>= 0` e `local_8 > 0`, percorre as entradas retornadas.
7. Para cada entrada:
   - lê o primeiro `int` da entrada em `iVar1`;
   - se `iVar1 != 0` e `iVar1 < 0x100`, verifica o byte em `entrada + 4` (segundo byte do campo de dados, inferência);
   - se o bit `0x80` desse byte estiver limpo, chama `FUN_1002d9a5(iVar1)`;
   - se estiver setado, chama `FUN_1002d96a(iVar1)`.
8. Avança 16 bytes para a próxima entrada e incrementa o contador até `local_8`.

## Globais / estruturas (offsets)
- `param_1 + 0x60c`: `char`, flag/estado que decide se usa caminho alternativo (`FUN_1001fd54`) (inferência).
- `param_1 + 0x614`: ponteiro para objeto de dispositivo de entrada, com vtable (inferência: DirectInput device).
- Vtable offset `+0x28`: método de leitura buffered de dados do dispositivo (inferência: `GetDeviceData`).
- Buffer local:
  - `local_208`: início do array de entradas, 512 bytes no total (`0x20` entradas de 16 bytes).
  - `local_204[508]`: restante do buffer.
  - `local_8`: quantidade de entradas solicitadas/retornadas.
- Entrada de 16 bytes (inferência):
  - offset `+0`: código/offset do evento (`iVar1`);
  - offset `+4`: campo de dados, cujo byte em `+1` (bits 8–15) é testado com `0x80`.

## Chamadas importantes
- `FUN_1001fd54()`: caminho alternativo quando `param_1 + 0x60c == 0` (função não identificada).
- Método vtable `+0x28` do dispositivo em `param_1 + 0x614`: leitura buffered de eventos (inferência).
- `FUN_1002d9a5(int)`: chamada quando o bit `0x80` do byte de dados está limpo (inferência: evento de pressionamento/ativação).
- `FUN_1002d96a(int)`: chamada quando o bit `0x80` do byte de dados está setado (inferência: evento de soltura/desativação).

## Pseudocódigo limpo

```c
void ProcessarDadosBufferizadosDoDispositivo(void *param_1)
{
    int resultado;
    int contador = 0;
    int quantidade = 0x20;
    unsigned char buffer[512]; // local_208 + local_204, inferência
    void **dispositivo;

    if (*(char *)((char *)param_1 + 0x60c) == '\0') {
        FUN_1001fd54();
        return;
    }

    dispositivo = *(void ***)((char *)param_1 + 0x614);

    resultado = ((int (__fastcall *)(void **, int, void *, int *, int))dispositivo[0])( // vtable +0x28, inferência
        dispositivo,
        0x10,
        buffer,
        &quantidade,
        0
    );

    if (resultado >= 0 && quantidade > 0) {
        int *entrada = (int *)buffer;

        do {
            int codigo = entrada[0];

            if (codigo != 0 && codigo < 0x100) {
                unsigned char byteDados = ((unsigned char *)&entrada[1])[1];

                if ((byteDados & 0x80) == 0) {
                    FUN_1002d9a5(codigo);
                } else {
                    FUN_1002d96a(codigo);
                }
            }

            entrada += 4; // avança 16 bytes
            contador++;
        } while (contador < quantidade);
    }
}
```