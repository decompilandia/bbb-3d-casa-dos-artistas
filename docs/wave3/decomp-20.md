# Relatório de decompilação — digest-20

Baseado exclusivamente em `docs/wave3/data/digest-20.txt`.

## 100a2cb0 (size 4358)
- Provável função: processamento de geometria/malha com buffers de vértices (short/float/int) e muitas variáveis locais numéricas.
- Sistema: cena/renderização.

## 100a1e90 (size 3601)
- Provável função: processamento similar ao anterior, com parâmetros curtos/floats/ints; pode ser variação de rotina de geometria.
- Sistema: cena/renderização.

## 100a00e0 (size 2160)
- Provável função: atualização/inicialização de estrutura com floats e doubles, chamando `FUN_10077090`.
- Sistema: runtime/avatar (atualização de estado numérico).

## 1009d2d9 (size 2073)
- Provável função: análise/decodificação de dados com buffers `ushort`/`byte`, loops e chamadas de parse/validação.
- Sistema: rede (processamento de pacote/mensagem).

## 1009c54d (size 1839)
- Provável função: reset de campos em `param_1` (offsets `0x5cc`, `0x5d0`) e chamadas de rotinas auxiliares; limpeza de estado.
- Sistema: rede (reset de conexão/estado).

## 100ae098 (size 1751)
- Provável função: cálculo com muitos floats e arrays locais, chamando rotinas de transformação/renderização.
- Sistema: avatar/animação (cálculo de pose/posições).

## 1009e725 (size 1727)
- Provável função: manipulação de `uint *param_2`, flags (`| 0x10`) e chamadas de serialização/codificação.
- Sistema: rede (montagem/envio de mensagem).

## 100a5560 (size 1719)
- Provável função: processamento de dados com múltiplos ponteiros int/float e variáveis numéricas.
- Sistema: cena/geometry (processamento de malha).

## 100a0c60 (size 1544)
- Provável função: leitura de bytes de buffer em `param_1 + 0x4868/0x486c` e decodificação de comando.
- Sistema: rede (decodificação de pacote).

## 100a1270 (size 1490)
- Provável função: decodificação similar à anterior, com acesso a buffer e bytes.
- Sistema: rede (decodificação de pacote).

## 100a43c0 (size 1482)
- Provável função: operações matemáticas puras com floats (transformação de vetores/matrizes).
- Sistema: utilidade matemática (cena).

## 100adb0f (size 1417)
- Provável função: atualização com floats e chamada a `FUN_100ae098`; coordena cálculo de animação.
- Sistema: avatar/animação.
