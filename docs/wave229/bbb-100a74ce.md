# Relatório de função `FUN_100a74ce`

## Nome provável (inferência)
`AdicionarEntradaDeRecurso` / `AddResourceSlot` — adiciona uma nova entrada (modo `param_2`) a um objeto com até 16 slots e cria/atualiza os recursos associados via dispositivo gráfico.

## Assinatura observada
```c
int FUN_100a74ce(void *obj, unsigned char modo);
```

## Retorno
- Índice (0-based) da entrada recém-adicionada em caso de sucesso.
- `-1` em caso de erro.

## Parâmetros
- `obj` (`param_1`): ponteiro para estrutura principal do objeto (inferência: mesh/brush/superfície com slots de recursos).
- `modo` (`param_2`): byte de tipo/modo da nova entrada; valores observados no `switch`: `0..8`.

## Passo a passo
1. Se `obj->campo_0xa8 == 0`, define erro global `DAT_100feaf4 = 0xE` e retorna `-1`.
2. Se `obj->quantidade (offset +0xFC) >= 16`, define erro global `DAT_100feaf4 = 0xC` e retorna `-1`.
3. Inicializa arrays locais:
   - 16 descritores de 32 bytes (`local_36c`/`local_364`);
   - 16 blocos de 20 bytes (`local_15c`), contendo 16 bytes de dados + 1 inteiro de índice;
   - 9 contadores (`local_2c` ... `local_0C`), um para cada modo `0..8`.
4. Salva a quantidade antiga em `indiceAntigo`.
5. Grava `modo` em `obj->modos[indiceAntigo]` (offset `+0x100 + i`).
6. Incrementa `obj->quantidade`.
7. Para cada entrada já existente (`i = 0 .. quantidade-1`):
   - define tamanho do descritor 32 bytes (`0x20`);
   - conforme o modo da entrada, copia dois templates de 16 bytes:
     - um para o descritor de 32 bytes;
     - um para o bloco de 20 bytes;
   - incrementa o contador do modo correspondente;
   - armazena nesse contador o índice da entrada.
8. Obtém o objeto gráfico em `obj->graficos (offset +0x54) -> campo_0x165`.
9. Chama `metodo_0x54(objetoGrafico, quantidade, descritores32, 0)`.
   - Se retorno não for `0` nem `0x8780014`, define erro global `DAT_100feaf4 = 6` e retorna `-1`.
10. Para cada entrada:
    - libera o recurso anterior em `obj->recursos[i]` (offset `+0x110 + i*4`), se existir;
    - chama `metodo_0x5C(objetoGrafico, descritor32[i], contador[i], dados16[i], &obj->recursos[i])`;
    - se retorno `< 0`, retorna `-1`.
11. Se todas as entradas forem processadas, retorna `indiceAntigo`.

## Globais e estruturas (offsets observados)

### Objeto principal (`obj`)
- `+0x54`: ponteiro para estrutura gráfica/dispositivo (inferência).
- `+0xA8`: inteiro; se zero, operação inválida (`erro 0xE`).
- `+0xFC`: quantidade atual de entradas; máximo observado `16`.
- `+0x100 + i`: byte de modo da entrada `i`.
- `+0x110 + i*4`: ponteiro/slot de recurso criado para a entrada `i`.

### Estrutura gráfica (`obj->+0x54`)
- `+0x165`: ponteiro para objeto usado nas chamadas `0x54` e `0x5C` (inferência: dispositivo/wrapper D3D).

### Objeto gráfico interno
- vtable `+0x54`: método de preparação/validação/criação em lote.
- vtable `+0x5C`: método de criação de recurso individual.

### Globais
- `DAT_100feaf4`: código de erro/status global.
- `DAT_100d3990` ... `DAT_100d3a10`: templates de 16 bytes para descritores, selecionados por modo.
- `DAT_100d3a20` ... `DAT_100d3aa0`: templates de 16 bytes para dados, selecionados por modo.

### Arrays locais
- `local_36c`/`local_364`: 16 descritores de 32 bytes.
- `local_15c`: 16 blocos de 20 bytes (16 bytes de dados + 1 inteiro).
- `local_2C`, `local_28`, `local_24`, `local_20`, `local_1C`, `local_18`, `local_14`, `local_10`, `local_0C`: contadores por modo `0..8`.

## Chamadas importantes
- `FUN_10076400(dest, src, 0x10)`: cópia de 16 bytes (inferência: `memcpy`).
- `_memset`: inicialização de memória.
- `objetoGrafico->vtable[0x54]`: chamada em lote com quantidade e descritores.
- `objetoGrafico->vtable[0x5C]`: criação individual de recurso por entrada.
- Liberação de recurso anterior via vtable `+0x08` (`Release`, inferência).

## Pseudocódigo limpo
```c
int AdicionarEntradaDeRecurso(void *obj, unsigned char modo) {
    if (obj->campo_0xA8 == 0) {
        g_erro = 0x0E;
        return -1;
    }

    if (obj->quantidade >= 16) {
        g_erro = 0x0C;
        return -1;
    }

    Descritor32 desc[16];
    Bloco20 bloco[16];
    int contadores[9] = {0};

    int indiceAntigo = obj->quantidade;

    obj->modos[indiceAntigo] = modo;   // +0x100
    obj->quantidade++;                 // +0xFC

    for (int i = 0; i < obj->quantidade; i++) {
        unsigned char m = obj->modos[i]; // +0x100 + i

        desc[i].tamanho = 0x20;

        switch (m) {
            case 0: copiar16(desc[i].template, TPL_DESC_0); copiar16(bloco[i].dados, TPL_DADOS_0); break;
            case 1: copiar16(desc[i].template, TPL_DESC_1); copiar16(bloco[i].dados, TPL_DADOS_1); break;
            case 2: copiar16(desc[i].template, TPL_DESC_2); copiar16(bloco[i].dados, TPL_DADOS_2); break;
            case 3: copiar16(desc[i].template, TPL_DESC_3); copiar16(bloco[i].dados, TPL_DADOS_3); break;
            case 4: copiar16(desc[i].template, TPL_DESC_4); copiar16(bloco[i].dados, TPL_DADOS_4); break;
            case 5: copiar16(desc[i].template, TPL_DESC_5); copiar16(bloco[i].dados, TPL_DADOS_5); break;
            case 6: copiar16(desc[i].template, TPL_DESC_6); copiar16(bloco[i].dados, TPL_DADOS_6); break;
            case 7: copiar16(desc[i].template, TPL_DESC_7); copiar16(bloco[i].dados, TPL_DADOS_7); break;
            case 8: copiar16(desc[i].template, TPL_DESC_8); copiar16(bloco[i].dados, TPL_DADOS_8); break;
            default:
                g_erro = 0x0E;
                return -1;
        }

        bloco[i].indice = contadores[m];
        contadores[m]++;
    }

    void *grafico = obj->graficos;          // +0x54
    void *dispositivo = grafico->campo_0x165; // +0x165

    int r = dispositivo->Metodo0x54(dispositivo, obj->quantidade, desc, 0);
    if (r != 0 && r != 0x8780014) {
        g_erro = 6;
        return -1;
    }

    for (int i = 0; i < obj->quantidade; i++) {
        if (obj->recursos[i] != NULL) {     // +0x110 + i*4
            obj->recursos[i]->Release();    // vtable +0x08, inferência
            obj->recursos[i] = NULL;
        }

        r = dispositivo->Metodo0x5C(
            dispositivo,
            &desc[i],
            bloco[i].indice,
            bloco[i].dados,
            &obj->recursos[i]
        );

        if (r < 0) {
            return -1;
        }
    }

    return indiceAntigo;
}
```