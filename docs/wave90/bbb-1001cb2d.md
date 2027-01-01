# Relatório de tradução — `FUN_1001cb2d`

## Nome provável
`RegisterStreamCommands` / registrador da biblioteca de streams (inferência). A função não executa lógica de I/O; apenas registra comandos nativos de stream em um interpretador (provavelmente BlitzBasic/Blitz3D), chamando repetidamente a função passada em `param_1`.

## Parâmetros
- `param_1` (`code *`): ponteiro para função de registro de comando nativo (inferência). Assinatura inferida: `void register(const char *nome, void *implementacao)`. Cada chamada associa um nome de comando (string) a uma função implementadora (`LAB_*`/`FUN_*`).

## Passo a passo
1. Registra o comando `Eof(stream)` → `LAB_1001c732`.
2. Registra `ReadAvail(stream)` → `LAB_1001c750`.
3. Registra `ReadByte(stream)` → `FUN_1001c76e`.
4. Registra `ReadShort(stream)` → `FUN_1001c79c`.
5. Registra `ReadInt(stream)` → `FUN_1001c7ca`.
6. Registra `ReadFloat(stream)` → `FUN_1001c7f8`.
7. Registra `ReadString(stream)` → `FUN_1001c827`.
8. Registra `ReadLine(stream)` → `FUN_1001c8e9`.
9. Registra `WriteByte(stream, byte)` → `LAB_1001c964`.
10. Registra `WriteShort(stream, short)` → `LAB_1001c989`.
11. Registra `WriteInt(stream, int)` → `LAB_1001c9ae`.
12. Registra `WriteFloat(stream, float)` → `LAB_1001c9ae` (mesmo handler de `WriteInt` — inferência: compartilha implementação ou coerção).
13. Registra `WriteString(stream, string)` → `FUN_1001c9d3`.
14. Registra `WriteLine(stream, string)` → `LAB_1001ca2f`.
15. Registra `CopyStream(src_stream, dest_stream)` → `FUN_1001ca84`.
16. Retorna.

## Globais / strings / offsets
- Strings de nome de comando (em `0x100e2xxx`):
  - `0x100e2428` → `"Eof(stream)"` (inferência do sufixo)
  - `0x100e2414` → `"ReadAvail(stream)"`
  - `0x100e2400` → `"ReadByte(stream)"`
  - `0x100e23ec` → `"ReadShort(stream)"`
  - `0x100e23dc` → `"ReadInt(stream)"`
  - `0x100e23c8` → `"ReadFloat(stream)"`
  - `0x100e23b4` → `"ReadString(stream)"`
  - `0x100e23a0` → `"ReadLine(stream)"`
  - `0x100e2388` → `"WriteByte(stream,byte)"`
  - `0x100e2370` → `"WriteShort(stream,short)"`
  - `0x100e235c` → `"WriteInt(stream,int)"`
  - `0x100e2344` → `"WriteFloat(stream,float)"`
  - `0x100e2328` → `"WriteString(stream,string)"`
  - `0x100e2310` → `"WriteLine(stream,string)"`
  - `0x100e22dc` → `"CopyStream(src_stream,dest_stream)"`
- Implementações referenciadas (em `0x1001cxxx`): `LAB_1001c732`, `LAB_1001c750`, `FUN_1001c76e`, `FUN_1001c79c`, `FUN_1001c7ca`, `FUN_1001c7f8`, `FUN_1001c827`, `FUN_1001c8e9`, `LAB_1001c964`, `LAB_1001c989`, `LAB_1001c9ae`, `FUN_1001c9d3`, `LAB_1001ca2f`, `FUN_1001ca84`.

## Chamadas importantes
- `param_1` (função de registro) — 15 invocações, uma por comando.
- Nenhuma outra chamada direta; toda a lógica de I/O está nas implementações referenciadas (não analisadas aqui).

## Pseudocódigo limpo
```c
void RegisterStreamCommands(void (*registerCmd)(const char*, void*)) {
    registerCmd("Eof(stream)",               LAB_1001c732);
    registerCmd("ReadAvail(stream)",          LAB_1001c750);
    registerCmd("ReadByte(stream)",           FUN_1001c76e);
    registerCmd("ReadShort(stream)",          FUN_1001c79c);
    registerCmd("ReadInt(stream)",            FUN_1001c7ca);
    registerCmd("ReadFloat(stream)",          FUN_1001c7f8);
    registerCmd("ReadString(stream)",         FUN_1001c827);
    registerCmd("ReadLine(stream)",           FUN_1001c8e9);
    registerCmd("WriteByte(stream,byte)",     LAB_1001c964);
    registerCmd("WriteShort(stream,short)",   LAB_1001c989);
    registerCmd("WriteInt(stream,int)",       LAB_1001c9ae);
    registerCmd("WriteFloat(stream,float)",   LAB_1001c9ae); // mesmo handler
    registerCmd("WriteString(stream,string)", FUN_1001c9d3);
    registerCmd("WriteLine(stream,string)",   LAB_1001ca2f);
    registerCmd("CopyStream(src,dest)",       FUN_1001ca84);
}
```

## Observações (inferência)
- `WriteInt` e `WriteFloat` compartilham o mesmo handler `LAB_1001c9ae`; pode ser uma implementação genérica que despacha pelo tipo ou uma coerção int/float no runtime.
- A distinção `LAB_` vs `FUN_` no Ghidra não implica diferença semântica necessária; ambas são endereços de código.
- Nomes exatos das strings não foram verificados byte-a-byte; os rótulos seguem o padrão visível nos identificadores `s__...` do decompilado.