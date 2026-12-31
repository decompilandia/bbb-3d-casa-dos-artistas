# FUN_1002a4ca — provável inserção de N cópias em vetor (std::vector::insert)

## Assinatura provável

```cpp
void insert(iterator pos, size_t count, const Element& value);
```

- `param_1` (`this`): objeto vetor.
- `param_2`: ponteiro/iterador para a posição de inserção.
- `param_3`: quantidade a inserir. O decompilador tipou como `undefined4 *`, mas o código o usa como inteiro/quantidade; tratar como artefato de decompilação (inferência).
- `param_4`: ponteiro para o elemento modelo a ser copiado.

## Estrutura acessada em `this`

| Offset | Significado provável |
|---|---|
| `this + 0x04` | ponteiro para o início do armazenamento (`begin`) |
| `this + 0x08` | ponteiro para o fim lógico (`end`) |
| `this + 0x0c` | ponteiro para o fim da capacidade alocada (`capacity end`) |

- Tamanho do elemento: `0x2c` bytes = 44 bytes.
- Cada elemento é copiado como 11 `DWORD`s (`0xb`).

## Passo a passo

1. Calcula a capacidade livre: `(capacity_end - end) / 0x2c`.
2. Se a capacidade livre for menor que `count`, realoca:
   - Calcula nova capacidade com crescimento: se o tamanho atual for maior que `count`, dobra o tamanho atual; caso contrário, usa `tamanho_atual + count`.
   - Aloca novo buffer com `operator_new`.
   - Copia os elementos anteriores a `pos` para o novo buffer.
   - Insere `count` cópias de `*param_4`.
   - Copia os elementos de `pos` até o fim antigo para depois das cópias inseridas.
   - Libera o buffer antigo com `FUN_10069565`.
   - Atualiza `begin`, `end` e `capacity end`.
3. Se não realoca, mas `count` for maior que a quantidade de elementos do sufixo `[pos, end)`:
   - Desloca o sufixo para a direita por `count` posições.
   - Preenche as posições restantes com cópias de `*param_4`.
   - Atualiza `end += count * 0x2c`.
4. Caso contrário, capacidade suficiente e `count <= sufixo`:
   - Desloca o sufixo para a direita por `count` posições dentro do mesmo buffer.
   - Preenche `count` posições em `pos` com cópias de `*param_4`.
   - Atualiza `end += count * 0x2c`.

## Chamadas importantes

- `operator_new`: alocação do novo buffer na realocação.
- `FUN_10069565`: liberação do buffer antigo na realocação (inferência).

## Pseudocódigo limpo

```cpp
void Vector::insert(iterator pos, size_t count, const Element& value) {
    Element* begin = this->begin_;
    Element* end = this->end_;
    Element* capEnd = this->capEnd_;

    size_t freeCap = (capEnd - end) / sizeof(Element);

    if (freeCap < count) {
        size_t oldSize = (end - begin) / sizeof(Element);
        size_t growth = (begin == nullptr || oldSize <= count) ? count : oldSize;
        size_t newCap = oldSize + growth;
        if (newCap < 0) newCap = 0;

        Element* newBuf = new Element[newCap];

        Element* dst = newBuf;
        for (Element* src = begin; src != pos; ++src, ++dst)
            *dst = *src;

        for (size_t i = 0; i < count; ++i, ++dst)
            *dst = value;

        Element* oldPos = pos;
        for (Element* src = oldPos; src != end; ++src, ++dst)
            *dst = *src;

        freeOldBuffer(begin);

        this->capEnd_ = newBuf + newCap;
        size_t oldSize2 = (end - begin) / sizeof(Element);
        this->begin_ = newBuf;
        this->end_ = newBuf + oldSize2 + count;
    } else {
        size_t suffix = (end - pos) / sizeof(Element);

        if (count > suffix) {
            Element* dst = pos + count;
            for (Element* src = pos; src != end; ++src, ++dst)
                *dst = *src;

            Element* fill = end;
            for (size_t i = 0; i < count - suffix; ++i, ++fill)
                *fill = value;

            for (Element* p = pos; p != end; ++p)
                *p = value;

            this->end_ = end + count;
        } else if (count != 0) {
            Element* src = end;
            Element* dst = end + count;
            while (src != pos) {
                --src;
                --dst;
                *dst = *src;
            }

            for (Element* p = pos; p != pos + count; ++p)
                *p = value;

            this->end_ = end + count;
        }
    }
}
```