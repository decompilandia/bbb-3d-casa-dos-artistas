# Relatório de Tradução — `Peek` (0x1008F4xx)

## 1. Identificação

| Item | Valor |
|---|---|
| Nome no binário | `Peek` (símbolo privado do CRT) |
| Nome provável | `std::istreambuf_iterator<char, std::char_traits<char>>::_Peek()` — **inferência** a partir da assinatura FLIRT do Visual Studio |
| Biblioteca | CRT do Microsoft Visual Studio (linkado estaticamente no executável) |
| Convenção | `thiscall` — `this` em `ECX` (o Ghidra rebaixou para `__fastcall` com `param_1`) |
| Retorno | `char` (1 byte, em `AL`) |
| Observação | A assinatura detectada tem **duas correspondências** (`_Peek()` e `_Peek() const`), o que indica que os campos gravados são `mutable` — típico de cache de peek em iteradores const. |

> **Aviso de contexto:** trata-se de código de biblioteca (CRT), não de lógica de jogo. Em um jogo Blitz3D/BBB3D, esse iterador é tipicamente usado por rotinas de parsing de texto/arquivo (`LoadText`, leitura de `.txt`, `.ini`, scripts). **Inferência.**

---

## 2. Parâmetros

| Parâmetro | Registro | Descrição |
|---|---|---|
| `param_1` | `ECX` | Ponteiro para `this` — o objeto iterador/estado de leitura |

Não há parâmetros explícitos; todo o estado vem do objeto.

---

## 3. Estrutura / offsets observados

Nenhuma variável global é tocada. Todo o estado está no objeto apontado por `this`:

| Offset | Tamanho | Uso observado | Significado provável |
|---|---|---|---|
| `0x00` | dword | Lido no início; escrito `0` nos caminhos de EOF | Ponteiro para o stream/streambuf de origem (ou cursor). `NULL` = esgotado |
| `0x04` | byte | Sempre escrito com o valor `1` | Flag de "peek executado / caractere válido em cache" — **inferência** |
| `0x05` | byte | Escrito com o byte retornado pela leitura; sempre retornado ao fim | Caractere em cache (o "peeked char") |

Os offsets `0x04` e `0x05` são bytes adjacentes, formando uma palavra em `0x04` — pode ser um campo de estado de 16 bits (flag + caractere). **Inferência.**

---

## 4. Passo a passo

1. **Testa a origem** — lê o dword em `0x00`. Se for `NULL`, o objeto já está esgotado e o bloco de leitura é pulado.
2. **Lê o próximo caractere** — chama `FUN_1008F413()` (ver §5). O retorno é um `int` (caractere como inteiro, com `-1` = `EOF`).
3. **Se o retorno for diferente de `-1`** (não-EOF):
   - grava o byte baixo em `0x05` (cache do caractere);
   - salta para o rótulo comum `LAB_1008F40A`.
4. **Se o retorno for `-1`** (EOF) **ou se a origem já era `NULL`**:
   - escreve `0` em `0x00`, invalidando o ponteiro do stream (equivalente a "iterador == `end()`").
5. **Rótulo comum `LAB_1008F40A`** (endereço `0x1008F40A`):
   - grava `1` no byte em `0x04`;
   - retorna o byte de `0x05`.

---

## 5. Chamadas importantes

| Endereço | Assinatura provável | Papel |
|---|---|---|
| `FUN_1008F413` | `std::basic_streambuf<char>::sbumpc()` ou `uflow()` — **inferência** | Consome/obtém o próximo caractere do buffer e devolve como `int_type` (`-1` = `EOF`). O Ghidra não mostrou argumentos; em `thiscall` o `ECX` deveria conter o ponteiro do streambuf lido em `0x00`. |

Detalhe relevante: `FUN_1008F413` está **imediatamente após** o fim desta função no binário (o rótulo `LAB_1008F40A` fica em `0x1008F40A`, e a callee em `0x1008F413`), o que sugere um helper pequeno do mesmo módulo/unidade de tradução do CRT. **Inferência.**

---

## 6. Comportamentos notáveis

- **Não há `sputbackc` visível.** Um `_Peek()` clássico de `istreambuf_iterator` faria `sbumpc()` seguido de `sputbackc()` para não consumir o caractere. Aqui só existe uma chamada. Ou o helper `FUN_1008F413` já é não-consumidor, ou há uma segunda chamada perdida/inline. **Inferência / incerteza.**
- **Valor de retorno em EOF é sujo.** No caminho de EOF o byte em `0x05` **não** é escrito; a função retorna o caractere previously em cache (lixo lógico). Quem chama precisa validar pelo ponteiro em `0x00`, não pelo retorno.
- **A flag em `0x04` é sempre `1`**, em ambos os caminhos — portanto não serve para distinguir sucesso de EOF. Ela marca apenas "houve operação de peek". **Inferência.**
- A comparação `iVar1 != -1` usa o `int` completo (`0xFFFFFFFF`), compatível com `char_traits<int_type>::eof()`.

---

## 7. Pseudocódigo limpo

```c
// thiscall: ECX = this
// Nome provável: std::istreambuf_iterator<char, char_traits<char>>::_Peek()  (inferência)

struct IteratorEstado          // layout reconstruído a partir dos offsets observados
{
    void *stream;              // 0x00 : stream/streambuf de origem (NULL = esgotado)
    char  flag;                // 0x04 : "peek executado" (sempre 1)  (inferência)
    char  peekch;              // 0x05 : caractere em cache
};

char Peek(struct IteratorEstado *it)
{
    if (it->stream != NULL) {
        int ch = StreamBuf_Sbumpc(it->stream);   // FUN_1008F413 (inferência)

        if (ch != -1) {                          // != eof
            it->peekch = (char)ch;
        } else {
            it->stream = NULL;                   // EOF -> invalida a origem
        }
    }
    // se stream já era NULL, nada a fazer

    it->flag = 1;                                // LAB_1008F40A

    return it->peekch;                           // em EOF devolve valor obsoleto
}
```

---

## 8. Resumo das inferências

1. Nome real: `_Peek()` de `std::istreambuf_iterator<char>` — baseado apenas na assinatura FLIRT do CRT.
2. `FUN_1008F413` = leitura de caractere de streambuf (`sbumpc`/`uflow`), retornando `int` com `-1` = EOF.
3. Significado dos campos `0x04` (flag) e `0x05` (cache) deduzido do padrão de uso, não de símbolos.
4. Ausência de `sputbackc` pode indicar helper não-consumidor ou descompilação incompleta.
5. Uso no jogo (parsing de texto/arquivo do Blitz3D) é especulativo.