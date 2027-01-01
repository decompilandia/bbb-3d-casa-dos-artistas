# Relatório de tradução — `FUN_1002ecbc`

## Nome provável (inferência)
`CopiarDadosDoBufferParaArrayCPU` / `AtualizarCacheDeVertices` — função que libera o cache local, trava um buffer associado, copia seus dados para um novo array alocado e destrava o buffer.

## Assinatura provável
```c
void __fastcall FUN_1002ecbc(void *obj); // param_1 = ponteiro para objeto/estrutura
```

## Parâmetros
- `param_1` / `obj`: ponteiro para estrutura/objeto que contém:
  - `+0x04`: ponteiro para objeto COM/buffer com vtable;
  - `+0x0c`: quantidade de elementos (`int`);
  - `+0x18`: ponteiro para array/cache local de dados (`void *`).

## Passo a passo
1. Guarda `param_1` em `local_8`.
2. Chama `FUN_1002eca4()` — provável preparação/liberação anterior (inferência).
3. Se `obj->data` em `+0x18` não for nulo:
   - libera esse buffer via `FUN_10069565(...)`;
   - zera `obj->data`.
4. Chama o método virtual no offset `+0x0c` do objeto em `obj->buffer` (`+0x04`), passando:
   - o próprio buffer;
   - constante `0x11`;
   - endereço de `local_8`;
   - `0`.
   - O resultado é tratado como código de sucesso/erro (`HRESULT`-like).
5. Se o resultado for `>= 0` (sucesso):
   - aloca `obj->count * 0x2c` bytes com `operator_new`;
   - armazena o ponteiro em `obj->data` (`+0x18`);
   - copia `obj->count * 0x2c` bytes de `local_8` para o novo array via `FUN_10076400`;
   - chama o método virtual no offset `+0x10` do buffer, provavelmente para destravar/liberar o acesso (inferência).

## Globais / estruturas (offsets observados)
- Estrutura principal (`param_1`):
  - `+0x04`: `void *buffer` — objeto com vtable, provavelmente buffer de vértices/índices (inferência).
  - `+0x0c`: `int count` — quantidade de elementos.
  - `+0x18`: `void *data` — cache local alocado dinamicamente.
- Tamanho por elemento: `0x2c` = 44 bytes (inferência).
- Vtable do buffer:
  - offset `+0x0c`: método de trava/acesso, provável `Lock` ou equivalente (inferência).
  - offset `+0x10`: método de destrava/liberação, provável `Unlock` ou equivalente (inferência).

## Chamadas importantes
- `FUN_1002eca4()` — preparação/liberação prévia (inferência).
- `FUN_10069565(ptr)` — liberação do cache anterior.
- `operator_new(size)` — alocação do novo cache.
- `FUN_10076400(dest, src, size)` — cópia de memória, provável `memcpy`.
- Método virtual `+0x0c` do buffer — trava/acessa dados e retorna ponteiro em `local_8`.
- Método virtual `+0x10` do buffer — destrava/libera acesso.

## Pseudocódigo limpo
```c
void __fastcall FUN_1002ecbc(void *obj)
{
    void *lockedData;
    int hr;

    lockedData = obj;

    FUN_1002eca4();

    if (*(void **)((char *)obj + 0x18) != NULL) {
        FUN_10069565(*(void **)((char *)obj + 0x18));
        *(void **)((char *)obj + 0x18) = NULL;
    }

    hr = (*(int (__thiscall *)(void *, int, void **, int))
          (**(void ***)*(void **)((char *)obj + 0x04) + 0x0c))(
          *(void **)((char *)obj + 0x04),
          0x11,
          &lockedData,
          0);

    if (hr >= 0) {
        int count = *(int *)((char *)obj + 0x0c);
        int size = count * 0x2c;

        void *newData = operator_new(size);
        *(void **)((char *)obj + 0x18) = newData;

        FUN_10076400(newData, lockedData, size);

        (*(void (__thiscall *)(void *))
         (**(void ***)*(void **)((char *)obj + 0x04) + 0x10))(
         *(void **)((char *)obj + 0x04));
    }
}
```