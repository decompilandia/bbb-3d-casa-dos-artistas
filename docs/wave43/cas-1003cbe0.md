# Relatório de função `FUN_1003cbe0`

## Nome provável
`SelecionarOuCriarFormatoDeTextura` / `TryCreateTextureWithBestDepth` (inferência).

## Assinatura observada
```c
bool __thiscall FUN_1003cbe0(
    int param_1,          // this / objeto dono
    undefined4 param_2,   // provável largura (inferência)
    undefined4 param_3,   // provável altura (inferência)
    int param_4,          // profundidade/formato solicitado; 0 = escolher automaticamente
    char param_5,         // flag: usar profundidade preferida do objeto
    int *param_6          // objeto/dispositivo com vtable
);
```

## Comportamento passo a passo

1. Se `param_4 != 0`, a função tenta criar/usar diretamente o formato/profundidade informado:
   - chama o método virtual `+0x54` de `param_6` com `(param_2, param_3, param_4, 0, 0)`;
   - retorna `true` se o resultado for `>= 0`.

2. Se `param_4 == 0` e `param_5 == false`, a função faz sondagem entre profundidades `16`, `24` e `32`:
   - para cada candidato `iVar4`:
     - chama `+0x54(param_6, param_2, param_3, iVar4, 0, 0)`;
     - se sucesso:
       - prepara buffer de tamanho `0x17c` (`uStack_17c = 0x17c`, restante zerado);
       - chama `+0x2c(param_6, &uStack_17c, 0)` para preencher/consultar descritor ou caps;
       - calcula pontuação:
         - `+1` se `(capsMask & 0x40) != 0`;
         - `+1` se `(capsMask & 0x04000000) != 0`;
         - `+1` se `(uStack_17c & 0x200) != 0`;
       - se a pontuação for `4`, retorna `true` imediatamente;
       - se for melhor que a melhor pontuação anterior, guarda `iVar4` como melhor candidato;
       - chama `+0x4c(param_6)` para liberar/encerrar o recurso temporário;
   - após o loop, se nenhum candidato funcionou, retorna `false`;
   - caso contrário, usa o melhor candidato encontrado.

3. Se `param_4 == 0` e `param_5 != false`, a função escolhe a profundidade a partir de flags do objeto:
   - lê `uVar3 = *(uint *)(*(int *)(param_1 + 0x74) + 0x98)`;
   - se bit `0x100` ativo: profundidade `32`;
   - senão, se bit `0x200` ativo: profundidade `24`;
   - senão, se bit `0x400` ativo: profundidade `16`;
   - senão: retorna `false`.

4. Ao final, com a profundidade escolhida em `iVar1`, chama novamente:
   - `+0x54(param_6, param_2, param_3, iVar1, 0, 0)`;
   - retorna `true` se o resultado for `>= 0`.

## Globais / estruturas / offsets

- `param_1 + 0x74`: ponteiro para subestrutura do objeto (inferência).
- `*(param_1 + 0x74) + 0x98`: dword de flags/configuração usada na escolha preferida (inferência).
- Buffer local de tamanho `0x17c` bytes:
  - primeiro dword inicializado com `0x17c`;
  - os demais `94` dwords zerados.
- `unaff_EBX`: registrador/local não rastreado pelo decompilador; usado como máscara de caps/flags na sondagem (inferência).
- `unaff_ESI`: registrador/local não rastreado; usado como melhor pontuação encontrada (inferência).
- Offsets de vtable observados em `param_6`:
  - `+0x2c`: consulta/preenchimento de descritor ou caps;
  - `+0x4c`: liberação/encerramento do recurso temporário;
  - `+0x54`: criação/teste do recurso com a profundidade informada.

## Chamadas importantes

- `(**(code **)(*param_6 + 0x54))(...)`:
  - criação ou teste do recurso para uma profundidade específica.
- `(**(code **)(*param_6 + 0x2c))(...)`:
  - obtenção de informações do recurso/caps após criação bem-sucedida.
- `(**(code **)(*param_6 + 0x4c))(...)`:
  - liberação/fechamento do recurso temporário durante a sondagem.

## Pseudocódigo limpo

```c
bool SelecionarOuCriarFormatoDeTextura(
    Objeto* self,
    int largura,
    int altura,
    int profundidadeSolicitada,
    bool usarPreferida,
    Dispositivo* dev
) {
    if (profundidadeSolicitada != 0) {
        return dev->Metodo_0x54(largura, altura, profundidadeSolicitada, 0, 0) >= 0;
    }

    if (!usarPreferida) {
        int melhorProfundidade = 0;
        int melhorPontuacao = /* valor inicial não rastreado */;

        for (int profundidade = 16; profundidade < 33; profundidade += 8) {
            if (dev->Metodo_0x54(largura, altura, profundidade, 0, 0) >= 0) {
                struct Descritor desc;
                desc.tamanho = 0x17c;
                memset(&desc + 1, 0, 0x17c - sizeof(desc.tamanho));

                dev->Metodo_0x2c(&desc, 0);

                int pontuacao = 0;
                if ((capsMask & 0x40) != 0) pontuacao++;
                if ((capsMask & 0x04000000) != 0) pontuacao++;
                if ((desc.campo & 0x200) != 0) pontuacao++;

                if (pontuacao == 4) {
                    return true;
                }

                if (melhorPontuacao < pontuacao) {
                    melhorProfundidade = profundidade;
                    melhorPontuacao = pontuacao;
                }

                dev->Metodo_0x4c();
            }
        }

        if (melhorProfundidade == 0) {
            return false;
        }

        profundidadeSolicitada = melhorProfundidade;
    } else {
        uint flags = *(uint *)(*(int *)(self + 0x74) + 0x98);

        if (flags & 0x100) {
            profundidadeSolicitada = 32;
        } else if (flags & 0x200) {
            profundidadeSolicitada = 24;
        } else if (flags & 0x400) {
            profundidadeSolicitada = 16;
        } else {
            return false;
        }
    }

    return dev->Metodo_0x54(largura, altura, profundidadeSolicitada, 0, 0) >= 0;
}
```