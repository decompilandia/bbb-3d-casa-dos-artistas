# Relatório de tradução – `FUN_100c1dd5`

## Nome provável
**Método de finalização/avanço de decodificação PNG com entrelaçamento Adam7**  
Inferência: comportamento compatível com leitor PNG (chunks `IDAT`, zlib, passes Adam7). Provável nome original próximo de `DecodePNG`, `ReadPNGData` ou método de imagem (`BBImage`/`CImage`).

## Parâmetros
- `this` / `param_1` (`undefined4`): objeto de imagem/contexto chamador; não é usado diretamente, apenas como variável temporária de pilha.
- `param_2` (`uint`): ponteiro para o **contexto de decodificação PNG** (`ctx`).

## Passo a passo
1. Incrementa o contador de linhas do passo Adam7 atual: `ctx->e4++`.
2. Se ainda não terminou o passo atual (`e4 < d0`), retorna.
3. Ao terminar o passo:
   - zera `e4`;
   - chama `FUN_100b8db3(ctx, ctx->e8, 0, passo+1)` para finalizar/combinar o passo;
   - incrementa o índice do passo (`+0x124`);
   - se a imagem é entrelaçada (`+0x123 !=