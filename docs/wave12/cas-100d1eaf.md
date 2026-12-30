```markdown
# Relatório de decompilação: `FUN_100d1eaf` (FMOD 3.72 / format.cpp)

## Nome provável
`FSOUND_LoadSample` / carregador interno de amostra de som via arquivo ou URL COM.  
**Inferência:** função do módulo `format.cpp` do FMOD 3.72; provavelmente usada pelo carregamento de `FSOUND_SAMPLE`, não a API pública direta.

## Assinatura observada
```c
int FUN_100d1eaf(
    int param_1,                 // handle/arquivo auxiliar? (usado só no sucesso)
    char *param_2,               // nome/caminho/URL do arquivo
    unsigned int param_3,        // não usado nesta função (reservado/inferido)
    unsigned int param_4,        // não usado nesta função (reservado/inferido)
    unsigned int *param_5,       // saída: tamanho do arquivo auxiliar (se param_1 != 0)
    unsigned int param_6,        // não usado nesta função (reservado/inferido)
    unsigned int *param_7,       // saída: tamanho convertido (bytes / 10000, inferido)
    FSOUND_SAMPLE **param_8      // saída: ponteiro da amostra alocada
);
```

## Retorno
- `1` = sucesso.
- `0` = falha; código de erro em `DAT_101337d8`.

Códigos observados:
- `10` (`0x0A`) = formato de arquivo inválido / extensão não suportada para o caso.
- `12` (`0x0C`) = erro de memória.
- `8` (`0x08`) = erro de criação/alocação de buffer/slot.
- `18` (`0x12`) = erro de media player / abertura COM.

## Visão geral
A função tenta localizar um slot livre em uma tabela global de amostras, aloca uma estrutura de 24 bytes para a amostra, cria um objeto COM de arquivo/stream, normaliza o caminho, abre o arquivo, obtém interfaces COM para leitura/tamanho e calcula o tamanho do conteúdo. Se houver um handle auxiliar (`param_1`), também obtém o tamanho desse handle.

## Passo a passo

1. Compara os últimos 4 caracteres de `param_2` com a constante `DAT_10111cd0`.
2. Se a extensão coincidir **e** o caminho não começar com `http://` nem `HTTP://`:
   - define erro `10`;
   - retorna `0`.
3. Aloca 24 bytes (`0x18`) para a estrutura da amostra.
4. Se a alocação falhar:
   - define erro `12`;
   - retorna `0`.
5. Inicializa `sample->slot = NULL`.
6. Procura um slot livre na tabela global:
   - índice inicial em `g->+0xAD4`;
   - limite superior `2 * índice inicial`;
   - cada registro tem tamanho `0x1DC`;
   - byte de flags em `registro + 0x3C`;
   - bit `0x40` indica slot ocupado.
7. Se não encontrar slot livre:
   - libera a estrutura;
   - define erro `8`;
   - retorna `0`.
8. Grava o endereço do slot em `sample->slot` e o backlink `slot + 0xC4 = sample`.
9. Chama `CoCreateInstance` usando:
   - CLSID em `DAT_101037a0`;
   - IID em `DAT_101037c0`;
   - resultado em `sample->fileObject` (`piVar6[1]`).
10. Se `CoCreateInstance` falhar:
    - zera `slot + 0xC4`;
    - libera a estrutura;
    - define erro `18`;
    - retorna `0`.
11. No sucesso da criação COM:
    - usa `param_8` temporariamente como índice;
    - substitui `/` por `\` em `param_2`;
    - converte `param_2` para wide char em `local_214` com `MultiByteToWideChar`;
    - chama método virtual `+0x34` do objeto COM com o caminho wide e `0`.
12. Se a abertura falhar:
    - chama rotina de limpeza da amostra;
    - define erro `10`;
    - retorna `0`.
13. Se a abertura for bem-sucedida:
    - `QueryInterface(IID em DAT_10103780)` → `sample[5]`;
    - chama método `+0x34` em `sample[5]` com `0`;
    - `QueryInterface(IID em DAT_10103770)` → `sample[2]`;
    - `QueryInterface(IID em DAT_101037D0)` → `sample[4]`;
    - `QueryInterface(IID em DAT_10103760)` → `sample[3]`.
14. Chama método `+0x2C` em `sample[4]`, escrevendo tamanho em `local_c/local_8`.
15. Se esse método falhar:
    - limpa a amostra;
    - define erro `18`;
    - retorna `0`.
16. Se for bem-sucedido:
    - `*param_7 = (local_c:local_8) / 10000`;
    - marca o slot: `slot->flags |= 0x40`;
    - se `param_1 != 0`:
      - seek para fim (`FUN_100d3156(param_1, 0, 2)`);
      - `*param_5 = FUN_100d3235(param_1)` (tell);
      - seek para início (`FUN_100d3156(param_1, 0, 0)`);
    - retorna `1`.

## Globais e estruturas inferidas

### Global de erro
- `DAT_101337d8`: último código de erro FMOD.

### Tabela global de slots
Base: `*(PTR_DAT_1011b8c4 + 0xAA8)`  
Índice/campo auxiliar: `*(PTR_DAT_1011b8c4 + 0xAD4)`

Registro de slot, tamanho `0x1DC`:
- `+0x00`: ponteiro/identificador do slot (base do registro).
- `+0x3C`: byte de flags; bit `0x40` = slot ocupado.
- `+0xC4`: backlink para a estrutura `FSOUND_SAMPLE` alocada.

### Estrutura da amostra alocada, tamanho `0x18` (6 dwords)
```c
struct Sample {
    void *slot;        // [0]
    void *fileObject;  // [1] objeto COM aberto
    void *iface2;      // [2] IID DAT_10103770
    void *iface3;      // [3] IID DAT_10103760
    void *iface4;      // [4] IID DAT_101037D0
    void *iface5;      // [5] IID DAT_10103780
};
```

### Constantes COM
- `DAT_10100420`: ponteiro para `CoCreateInstance` (inferido).
- `DAT_101000f4`: ponteiro para `MultiByteToWideChar` (inferido).
- `DAT_101037A0`: CLSID do objeto COM (inferido).
- `DAT_101037C0`: IID usado na criação COM (inferido).
- `DAT_10103780`, `DAT_10103770`, `DAT_101037D0`, `DAT_10103760`: IIDs usados em `QueryInterface` (inferidos).

## Chamadas importantes
- `FUN_100d1c30`: provável `strlen`/`lstrlen`.
- `FUN_100d1d6c`: provável comparação de strings com tamanho (`strncmp`/`strnicmp`).
- `FUN_100d25e1`: alocador com rastreio de origem.
- `FUN_100d2588`: liberador com rastreio de origem.
- `FUN_100d2113`: limpeza da amostra/interfaces (inferido).
- `FUN_100d3156`: seek em handle auxiliar (inferido).
- `FUN_100d3235`: tell em handle auxiliar (inferido).
- `CoCreateInstance` via `DAT_10100420`.
- `MultiByteToWideChar` via `DAT_101000f4`.
- Métodos virtuais COM:
  - `+0x34`: abrir/commit (inferido).
  - `+0x2C`: obter tamanho (inferido).

## Pseudocódigo limpo

```c
int LoadSample(int auxFile, char *path, unsigned mode, unsigned offset,
               unsigned *outAuxSize, unsigned reserved,
               unsigned *outSizeUnits, Sample **outSample)
{
    int extCmp = StrNCmp(path + strlen(path) - 4, EXT_CONST, 4);

    if (extCmp == 0 &&
        StrNCmp(path, "http://", 7) != 0 &&
        StrNCmp(path, "HTTP://", 7) != 0) {
        gLastError = 10; // FSOUND_ERR_FILE_FORMAT (inferido)
        return 0;
    }

    Sample *s = Alloc(0x18, ...);
    *outSample = s;
    if (!s) {
        gLastError = 12;
        return 0;
    }

    s->slot = NULL;

    int idx = g->nextIndex;
    int limit = idx * 2;
    if (idx < limit) {
        byte *flags = (byte *)(idx * 0x1DC + 0x3C + g->slotTableBase);
        do {
            if ((*flags & 0x40) == 0) {
                s->slot = (void *)(idx * 0x1DC + g->slotTableBase);
                break;
            }
            idx++;
            flags += 0x1DC;
        } while (idx < limit);
    }

    if (!s->slot) {
        Free(s, ...);
        gLastError = 8;
        return 0;
    }

    ((Slot *)s->slot)->backref = s;

    HRESULT hr = CoCreateInstance(CLSID_CONST, NULL, CLSCTX_INPROC_SERVER,
                                  IID_CONST, &s->fileObject);
    if (FAILED(hr)) {
        ((Slot *)s->slot)->backref = NULL;
        Free(s, ...);
        gLastError = 18;
        return 0;
    }

    // normaliza separadores
    for (size_t i = 0; i < strlen(path); i++)
        if (path[i] == '/') path[i] = '\\';

    wchar_t wpath[260];
    MultiByteToWideChar(CP_ACP, 0, path, -1, wpath, 260);

    hr = s->fileObject->Open(wpath, 0); // método +0x34
    if (FAILED(hr)) {
        CleanupSample(s);
        gLastError = 10;
        return 0;
    }

    s->fileObject->QueryInterface(IID_10103780, &s->iface5);
    s->iface5->Method0x34(0);

    s->fileObject->QueryInterface(IID_10103770, &s->iface2);
    s->fileObject->QueryInterface(IID_101037D0, &s->iface4);
    s->fileObject->QueryInterface(IID_10103760, &s->iface3);

    unsigned long long size;
    hr = s->iface4->GetSize(&size); // método +0x2C
    if (FAILED(hr)) {
        CleanupSample(s);
        gLastError = 18;
        return 0;
    }

    *outSizeUnits = (unsigned)(size / 10000);
    ((Slot *)s->slot)->flags |= 0x40;

    if (auxFile != 0) {
        Seek(auxFile, 0, SEEK_END);
        *outAuxSize = Tell(auxFile);
        Seek(auxFile, 0, SEEK_SET);
    }

    return 1;
}
```

## Observações
- `param_3`, `param_4` e `param_6` não são usados no trecho decompilado; podem ser parâmetros reservados da API interna.
- `param_8` é reutilizado como contador de laço; no pseudocódigo foi substituído por variável local.
- Os nomes de IIDs/CLSIDs e o significado exato dos métodos COM são inferências, pois apenas endereços e offsets estão disponíveis.
```

Need final only. Ensure no extra.```markdown
# Relatório de decompilação: `FUN_100d1eaf` (FMOD 3.72 / format.cpp)

## Nome provável
`FSOUND_LoadSample` / carregador interno de amostra de som via arquivo ou URL COM.  
**Inferência:** função do módulo `format.cpp` do FMOD 3.72; provavelmente usada pelo carregamento de `FSOUND_SAMPLE`, não a API pública direta.

## Assinatura observada
```c
int FUN_100d1eaf(
    int param_1,                 // handle/arquivo auxiliar? (usado só no sucesso)
    char *param_2,               // nome/caminho/URL do arquivo
    unsigned int param_3,        // não usado nesta função (reservado/inferido)
    unsigned int param_4,        // não usado nesta função (reservado/inferido)
    unsigned int *param_5,       // saída: tamanho do arquivo auxiliar (se param_1 != 0)
    unsigned int param_6,        // não usado nesta função (reservado/inferido)
    unsigned int *param_7,       // saída: tamanho convertido (bytes / 10000, inferido)
    FSOUND_SAMPLE **param_8      // saída: ponteiro da amostra alocada
);
```

## Retorno
- `1` = sucesso.
- `0` = falha; código de erro em `DAT_101337d8`.

Códigos observados:
- `10` (`0x0A`) = formato de arquivo inválido / extensão não suportada para o caso.
- `12` (`0x0C`) = erro de memória.
- `8` (`0x08`) = erro de criação/alocação de buffer/slot.
- `18` (`0x12`) = erro de media player / abertura COM.

## Visão geral
A função tenta localizar um slot livre em uma tabela global de amostras, aloca uma estrutura de 24 bytes para a amostra, cria um objeto COM de arquivo/stream, normaliza o caminho, abre o arquivo, obtém interfaces COM para leitura/tamanho e calcula o tamanho do conteúdo. Se houver um handle auxiliar (`param_1`), também obtém o tamanho desse handle.

## Passo a passo

1. Compara os últimos 4 caracteres de `param_2` com a constante `DAT_10111cd0`.
2. Se a extensão coincidir **e** o caminho não começar com `http://` nem `HTTP://`:
   - define erro `10`;
   - retorna `0`.
3. Aloca 24 bytes (`0x18`) para a estrutura da amostra.
4. Se a alocação falhar:
   - define erro `12`;
   - retorna `0`.
5. Inicializa `sample->slot = NULL`.
6. Procura um slot livre na tabela global:
   - índice inicial em `g->+0xAD4`;
   - limite superior `2 * índice inicial`;
   - cada registro tem tamanho `0x1DC`;
   - byte de flags em `registro + 0x3C`;
   - bit `0x40` indica slot ocupado.
7. Se não encontrar slot livre:
   - libera a estrutura;
   - define erro `8`;
   - retorna `0`.
8. Grava o endereço do slot em `sample->slot` e o backlink `slot + 0xC4 = sample`.
9. Chama `CoCreateInstance` usando:
   - CLSID em `DAT_101037a0`;
   - IID em `DAT_101037c0`;
   - resultado em `sample->fileObject` (`piVar6[1]`).
10. Se `CoCreateInstance` falhar:
    - zera `slot + 0xC4`;
    - libera a estrutura;
    - define erro `18`;
    - retorna `0`.
11. No sucesso da criação COM:
    - usa `param_8` temporariamente como índice;
    - substitui `/` por `\` em `param_2`;
    - converte `param_2` para wide char em `local_214` com `MultiByteToWideChar`;
    - chama método virtual `+0x34` do objeto COM com o caminho wide e `0`.
12. Se a abertura falhar:
    - chama rotina de limpeza da amostra;
    - define erro `10`;
    - retorna `0`.
13. Se a abertura for bem-sucedida:
    - `QueryInterface(IID em DAT_10103780)` → `sample[5]`;
    - chama método `+0x34` em `sample[5]` com `0`;
    - `QueryInterface(IID em DAT_10103770)` → `sample[2]`;
    - `QueryInterface(IID em DAT_101037D0)` → `sample[4]`;
    - `QueryInterface(IID em DAT_10103760)` → `sample[3]`.
14. Chama método `+0x2C` em `sample[4]`, escrevendo tamanho em `local_c/local_8`.
15. Se esse método falhar:
    - limpa a amostra;
    - define erro `18`;
    - retorna `0`.
16. Se for bem-sucedido:
    - `*param_7 = (local_c:local_8) / 10000`;
    - marca o slot: `slot->flags |= 0x40`;
    - se `param_1 != 0`:
      - seek para fim (`FUN_100d3156(param_1, 0, 2)`);
      - `*param_5 = FUN_100d3235(param_1)` (tell);
      - seek para início (`FUN_100d3156(param_1, 0, 0)`);
    - retorna `1`.

## Globais e estruturas inferidas

### Global de erro
- `DAT_101337d8`: último código de erro FMOD.

### Tabela global de slots
Base: `*(PTR_DAT_1011b8c4 + 0xAA8)`  
Índice/campo auxiliar: `*(PTR_DAT_1011b8c4 + 0xAD4)`

Registro de slot, tamanho `0x1DC`:
- `+0x00`: ponteiro/identificador do slot (base do registro).
- `+0x3C`: byte de flags; bit `0x40` = slot ocupado.
- `+0xC4`: backlink para a estrutura `FSOUND_SAMPLE` alocada.

### Estrutura da amostra alocada, tamanho `0x18` (6 dwords)
```c
struct Sample {
    void *slot;        // [0]
    void *fileObject;  // [1] objeto COM aberto
    void *iface2;      // [2] IID DAT_10103770
    void *iface3;      // [3] IID DAT_10103760
    void *iface4;      // [4] IID DAT_101037D0
    void *iface5;      // [5] IID DAT_10103780
};
```

### Constantes COM
- `DAT_10100420`: ponteiro para `CoCreateInstance` (inferido).
- `DAT_101000f4`: ponteiro para `MultiByteToWideChar` (inferido).
- `DAT_101037A0`: CLSID do objeto COM (inferido).
- `DAT_101037C0`: IID usado na criação COM (inferido).
- `DAT_10103780`, `DAT_10103770`, `DAT_101037D0`, `DAT_10103760`: IIDs usados em `QueryInterface` (inferidos).

## Chamadas importantes
- `FUN_100d1c30`: provável `strlen`/`lstrlen`.
- `FUN_100d1d6c`: provável comparação de strings com tamanho (`strncmp`/`strnicmp`).
- `FUN_100d25e1`: alocador com rastreio de origem.
- `FUN_100d2588`: liberador com rastreio de origem.
- `FUN_100d2113`: limpeza da amostra/interfaces (inferido).
- `FUN_100d3156`: seek em handle auxiliar (inferido).
- `FUN_100d3235`: tell em handle auxiliar (inferido).
- `CoCreateInstance` via `DAT_10100420`.
- `MultiByteToWideChar` via `DAT_101000f4`.
- Métodos virtuais COM:
  - `+0x34`: abrir/commit (inferido).
  - `+0x2C`: obter tamanho (inferido).

## Pseudocódigo limpo

```c
int LoadSample(int auxFile, char *path, unsigned mode, unsigned offset,
               unsigned *outAuxSize, unsigned reserved,
               unsigned *outSizeUnits, Sample **outSample)
{
    int extCmp = StrNCmp(path + strlen(path) - 4, EXT_CONST, 4);

    if (extCmp == 0 &&
        StrNCmp(path, "http://", 7) != 0 &&
        StrNCmp(path, "HTTP://", 7) != 0) {
        gLastError = 10; // FSOUND_ERR_FILE_FORMAT (inferido)
        return 0;
    }

    Sample *s = Alloc(0x18, ...);
    *outSample = s;
    if (!s) {
        gLastError = 12;
        return 0;
    }

    s->slot = NULL;

    int idx = g->nextIndex;
    int limit = idx * 2;
    if (idx < limit) {
        byte *flags = (byte *)(idx * 0x1DC + 0x3C + g->slotTableBase);
        do {
            if ((*flags & 0x40) == 0) {
                s->slot = (void *)(idx * 0x1DC + g->slotTableBase);
                break;
            }
            idx++;
            flags += 0x1DC;
        } while (idx < limit);
    }

    if (!s->slot) {
        Free(s, ...);
        gLastError = 8;
        return 0;
    }

    ((Slot *)s->slot)->backref = s;

    HRESULT hr = CoCreateInstance(CLSID_CONST, NULL, CLSCTX_INPROC_SERVER,
                                  IID_CONST, &s->fileObject);
    if (FAILED(hr)) {
        ((Slot *)s->slot)->backref = NULL;
        Free(s, ...);
        gLastError = 18;
        return 0;
    }

    // normaliza separadores
    for (size_t i = 0; i < strlen(path); i++)
        if (path[i] == '/') path[i] = '\\';

    wchar_t wpath[260];
    MultiByteToWideChar(CP_ACP, 0, path, -1, wpath, 260);

    hr = s->fileObject->Open(wpath, 0); // método +0x34
    if (FAILED(hr)) {
        CleanupSample(s);
        gLastError = 10;
        return 0;
    }

    s->fileObject->QueryInterface(IID_10103780, &s->iface5);
    s->iface5->Method0x34(0);

    s->fileObject->QueryInterface(IID_10103770, &s->iface2);
    s->fileObject->QueryInterface(IID_101037D0, &s->iface4);
    s->fileObject->QueryInterface(IID_10103760, &s->iface3);

    unsigned long long size;
    hr = s->iface4->GetSize(&size); // método +0x2C
    if (FAILED(hr)) {
        CleanupSample(s);
        gLastError = 18;
        return 0;
    }

    *outSizeUnits = (unsigned)(size / 10000);
    ((Slot *)s->slot)->flags |= 0x40;

    if (auxFile != 0) {
        Seek(auxFile, 0, SEEK_END);
        *outAuxSize = Tell(auxFile);
        Seek(auxFile, 0, SEEK_SET);
    }

    return 1;
}
```

## Observações
- `param_3`, `param_4` e `param_6` não são usados no trecho decompilado; podem ser parâmetros reservados da API interna.
- `param_8` é reutilizado como contador de laço; no pseudocódigo foi substituído por variável local.
- Os nomes de IIDs/CLSIDs e o significado exato dos métodos COM são inferências, pois apenas endereços e offsets estão disponíveis.
```