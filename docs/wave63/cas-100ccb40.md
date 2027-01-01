# Relatório de função decompilada

## Nome provável
`UnlockSoundBuffer` / wrapper de `IDirectSoundBuffer::Unlock` (inferência).

## Assinatura observada
```c
uint FUN_100ccb40(int param_1, byte *param_2, byte *param_3, int param_4, int param_5)
```

## Parâmetros
- `param_1`: objeto de som/canal que contém ponteiro para buffer DirectSound (inferência).
- `param_2`: ponteiro para a primeira região de dados bloqueada (`pvAudioPtr1`).
- `param_3`: ponteiro para a segunda região de dados bloqueada (`pvAudioPtr2`), pode ser `NULL`.
- `param_4`: tamanho em bytes da primeira região (`dwAudioBytes1`).
- `param_5`: tamanho em bytes da segunda região (`dwAudioBytes2`).

## Passo a passo
1. Verifica se existe buffer associado em `param_1 + 0x168`.
2. Se não existir:
   - define `DAT_101337d8 = 0xc`;
   - retorna valor com byte baixo zerado, efetivamente falha/`0` (inferência de artefato de decompilação).
3. Se existir:
   - se o bit `0x8` de `*(byte*)(param_1 + 0x124)` estiver ativo, converte amostras 8-bit aplicando XOR `0x80` em cada byte de `param_2` (tamanho `param_4`) e de `param_3` (tamanho `param_5`), quando os ponteiros forem válidos e tamanhos não nulos;
   - chama a função da vtable no offset `0x4c` do objeto em `param_1 + 0x168`, passando o próprio objeto, `param_2`, `param_4`, `param_3`, `param_5`;
   - interpreta o retorno: se for `0` (`DS_OK`), retorna `1`; caso contrário, retorna `0` (inferência de booleano de sucesso).

## Globais e estruturas
- `param_1 + 0x168`: ponteiro para `IDirectSoundBuffer` (inferência).
- `param_1 + 0x124`: byte de flags; bit `0x8` indica necessidade de conversão de amostras 8-bit por XOR `0x80` (inferência).
- `DAT_101337d8`: global usada para armazenar código de erro/estado, recebe `0xc` quando não há buffer (inferência).
- Offset de vtable `0x4c`: corresponde a `IDirectSoundBuffer::Unlock` (inferência forte).

## Chamadas importantes
- `(**(code **)(**(int **)(param_1 + 0x168) + 0x4c))(...)`: chamada virtual para `Unlock` do buffer DirectSound.

## Pseudocódigo limpo
```c
uint UnlockSoundBuffer(void *soundObj,
                      byte *region1, byte *region2,
                      int size1, int size2)
{
    IDirectSoundBuffer *dsBuffer = *(IDirectSoundBuffer **)((char *)soundObj + 0x168);

    if (dsBuffer == NULL) {
        g_lastError = 0xc;
        return 0;
    }

    if (((*(byte *)((char *)soundObj + 0x124)) & 0x08) != 0) {
        if (region1 != NULL && size1 != 0) {
            for (int i = 0; i < size1; i++)
                region1[i] ^= 0x80;
        }
        if (region2 != NULL && size2 != 0) {
            for (int i = 0; i < size2; i++)
                region2[i] ^= 0x80;
        }
    }

    HRESULT hr = dsBuffer->Unlock(region1, size1, region2, size2);
    return (hr == 0) ? 1 : 0;
}
```