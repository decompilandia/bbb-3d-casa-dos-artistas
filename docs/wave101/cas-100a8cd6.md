# Relatório de tradução — `FUN_100a8cd6`

## Nome provável
Wrapper de leitura de arquivo / operação de E/S com handle interno (provável `ReadFile` ou equivalente) — **inferência**.

## Assinatura observada
```c
undefined8 FUN_100a8cd6(
    uint param_1,          // handle/ID interno do arquivo ou recurso
    undefined4 param_2,    // provável ponteiro para buffer de destino
    undefined4 param_3,    // provável quantidade de bytes solicitada
    undefined4 param_4     // provável OVERLAPPED/parâmetro extra da E/S
);
```

## Retorno
Retorna `undefined8` montado como `CONCAT44(local_8, iVar2)`:
- **parte baixa (32 bits):** status da operação (`iVar2`);
- **parte alta (32 bits):** quantidade efetivamente lida/processada (`local_8`).

Em caso de falha, ambos tendem a ser `-1`.

## Passo a passo
1. Inicializa `local_8 = param_3`.
2. Resolve o handle interno chamando `FUN_100a8b79(param_1)`.
3. Se a resolução retornar `-1`:
   - obtém ponteiro para variável global de erro via `FUN_1009dd1d()`;
   - define erro `9`;
   - define `iVar2 = -1` e `local_8 = 0xFFFFFFFF`;
   - segue para retorno.
4. Caso contrário, chama a função apontada por `DAT_101001e4`, passando:
   - handle resolvido;
   - `param_2` (buffer);
   - `&local_8` (quantidade lida/escrita);
   - `param_4`.
5. Se essa chamada retornar `-1`:
   - obtém código de erro do sistema via `DAT_10100188`;
   - se for diferente de zero, registra o erro via `FUN_1009dcaa(iVar4)`;
   - define `iVar2 = -1` e `local_8 = 0xFFFFFFFF`.
6. Se não houve falha, acessa a estrutura associada a `param_1` na tabela `DAT_1016a4a0` e limpa o bit `0x02` do byte no offset `+4` da entrada.
7. Retorna `CONCAT44(local_8, iVar2)`.

## Globais e estruturas relevantes
- `DAT_101001e4`: ponteiro de função usado para a operação de E/S — **inferência: provável `ReadFile` ou função equivalente**.
- `DAT_10100188`: ponteiro de função usado para obter erro do sistema — **inferência: provável `GetLastError`**.
- `FUN_1009dd1d`: retorna ponteiro para variável global de erro; recebe código `9` em falha de resolução de handle.
- `FUN_1009dcaa`: registra/propaga erro do sistema — **inferência**.
- `FUN_100a8b79`: resolve `param_1` para handle interno; retorna `-1` se inválido — **inferência**.
- `DAT_1016a4a0`: tabela/array de blocos de estruturas.
  - Acesso: `(&DAT_1016a4a0)[param_1 >> 5]`
  - Dentro do bloco: `+ 4 + (param_1 & 0x1F) * 0x24`
  - Tamanho aparente de cada entrada: `0x24` (36 bytes).
  - Campo alterado: byte no offset `+4` da entrada, com limpeza do bit `0x02` (`*pbVar1 &= 0xFD`).

## Chamadas importantes
- `FUN_100a8b79(param_1)` — resolução de handle.
- `FUN_1009dd1d()` — acesso à variável global de erro.
- `DAT_101001e4(...)` — operação principal de E/S.
- `DAT_10100188()` — obtenção de erro do sistema.
- `FUN_1009dcaa(iVar4)` — registro de erro do sistema.

## Pseudocódigo limpo
```c
uint64_t FUN_100a8cd6(uint id, void *buffer, uint tamanho, void *extra)
{
    int status = 0;          // iVar2
    uint bytes = tamanho;    // local_8

    int handle = FUN_100a8b79(id);
    if (handle == -1) {
        int *erro = FUN_1009dd1d();
        *erro = 9;
        status = -1;
        bytes = 0xFFFFFFFF;
    } else {
        status = ((fn_io)DAT_101001e4)(handle, buffer, &bytes, extra);

        if (status == -1) {
            int err = ((fn_getlasterror)DAT_10100188)();
            if (err != 0) {
                FUN_1009dcaa(err);
            }
            status = -1;
            bytes = 0xFFFFFFFF;
        } else {
            byte *flags = (byte *)(((&DAT_1016a4a0)[id >> 5])
                                 + 4
                                 + (id & 0x1F) * 0x24);
            *flags &= 0xFD; // limpa bit 0x02
        }
    }

    return ((uint64_t)bytes << 32) | (uint32_t)status;
}
```