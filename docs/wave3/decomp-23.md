# Relatório wave3 — digest-23

Base: `docs/wave3/data/digest-23.txt` (12 funções, apenas digest).

## 100cb19f (size 2597)
- Provável: rotina grande de análise/decodificação de dados binários (parâmetros `byte *` e `undefined4 *`, buffers locais, chamadas a helpers e a si mesma).
- Sistema: utilidade/runtime (processamento de buffer/pacote), possivelmente rede.

## 100c39a0 (size 2031)
- Provável: processamento iterativo de estruturas/buffers (`uint *`, `int *`, `uint`), com chamadas a helpers de faixa 100c8/100c9.
- Sistema: runtime/cena (manipulação de dados estruturados).

## 100c8bbf (size 1430)
- Provável: escrita/serialização em buffer (`byte *`, contadores `uint`, ponteiros para buffers), recursiva.
- Sistema: utilidade (serialização de dados), possivelmente rede.

## 100c5d2c (size 1371)
- Provável: despacho/processamento com estado (`int *`), uso de shorts e ponteiro de código local, recursivo.
- Sistema: runtime (callback/dispatch).

## 100c97ba (size 1247)
- Provável: cálculo numérico em arrays de inteiros (`short *`, `int *`), com muitos buffers locais de tamanho fixo.
- Sistema: cena/avatar (transformações/álgebra).

## 100c9c99 (size 967)
- Provável: variante similar à anterior, processamento de arrays e parâmetros int/short.
- Sistema: cena/avatar (transformações/álgebra).

## 100c6877 (size 942)
- Provável: operação sobre estrutura (`int`, `undefined4 *`) com chamadas a helpers 100c6524/100c6624/100c6c25 e recursão.
- Sistema: runtime (gerenciamento de recursos/objetos).

## 100c7487 (size 913)
- Provável: processamento de listas/arrays (`int *`, `int *`) com buffer local de 64 ints e helpers 100c6xxx.
- Sistema: runtime (manipulação de coleções).

## 100c920d (size 911)
- Provável: rotina complexa com muitos parâmetros e buffers numéricos (`uint`, `int *`, `uint *`), recursiva.
- Sistema: utilidade (processamento/compressão de dados), possivelmente cena.

## 100ca060 (size 715)
- Provável: operação sobre bytes e ponteiros (`byte *`, `uint`), com acesso a campos de estrutura (`param_5 + 0x34` etc.).
- Sistema: utilidade/rede (manipulação de buffer).

## 100c6287 (size 669)
- Provável: manipulação de strings/caminhos (buffers locais de 260 bytes e 257 ints, `char`, `int *`).
- Sistema: utilidade/runtime (strings/arquivos).

## 100cc44d (size 645)
- Provável: utilitário de ponto flutuante (retorna `float10`, checa padrões `0x7ff0` típicos de NaN/infinito), chama helpers matemáticos.
- Sistema: utilidade (matemática de ponto flutuante).
