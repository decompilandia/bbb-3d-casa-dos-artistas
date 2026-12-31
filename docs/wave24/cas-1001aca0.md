# Relatório de tradução — `FUN_1001aca0`

## Nome provável
`Register3DCommands` / `RegistrarComandos3D` *(inferência)*.

## Parâmetros
- `param_1`: ponteiro para função/callback de registro de comandos (`code *`), recebendo:
  1. uma string com a assinatura/nome do comando;
  2. um ponteiro para a implementação do comando.

## O que a função faz
A função não executa lógica de jogo diretamente. Ela registra, em sequência, uma grande quantidade de comandos da API 3D do Blitz3D, chamando o callback `param_1` para cada par `(assinatura_do_comando, handler)`.

Os handlers são funções internas identificadas por rótulos `LAB_...` e, em alguns casos, `FUN_...`. As strings são assinaturas de comandos com nomes e parâmetros, por exemplo `CreateMesh`, `LoadTexture`, `EntityX`, `CollisionX`, etc.

## Passo a passo
1. Recebe o callback de registro em `param_1`.
2. Invoca o callback para comandos de configuração/renderização inicial, como `LoaderMatrix`, `HWMultiTex`, `GfxDriverCaps3D`, `WBuffer`, `Dither`, `AntiAlias`, `WireFrame`, `AmbientLight`.
3. Registra comandos de colisão e mundo: `ClearCollisions`, `Collisions`, `UpdateWorld`, `CaptureWorld`, `RenderWorld`, `ClearWorld`.
4. Registra comandos de texturas: criação, carregamento, liberação, blend, coordenadas, escala, rotação, posição, dimensões, nome, cubemap, buffer e filtros.
5. Registra comandos de brushes/materiais: criação, carregamento, liberação, cor, alpha, brilho, textura, blend e FX.
6. Registra comandos de meshes e superfícies: carregamento, criação de primitivas, cópia, transformação, pintura, adição, normais, dimensões, interseção, contagem, criação/obtenção de superfícies, vértices e triângulos.
7. Registra comandos de câmera, projeção e picking: criação, zoom, range, cores de limpeza, viewport, névoa, projeção e resultados de `Picked...`.
8. Registra comandos de luzes, pivots, sprites, MD2, BSP, mirrors, planes, terrain e listener.
9. Registra comandos de entidades: transformação, animação, hierarquia, aparência, visibilidade, liberação, nome e classe.
10. Registra comandos de colisão detalhada: `EntityCollided`, `CountCollisions`, `CollisionX/Y/Z`, normais, tempo, entidade, superfície e triângulo.
11. Registra comandos de transformação de entidades: `MoveEntity`, `TurnEntity`, `TranslateEntity`, `PositionEntity`, `ScaleEntity`, `RotateEntity`, `PointEntity`, `AlignToVector`.
12. Registra comandos de animação: `SetAnimTime`, `Animate`, `SetAnimKey`, `AddAnimSeq`, `ExtractAnimSeq`, `AnimSeq`, `AnimTime`, `AnimLength`, `Animating`.
13. Registra comandos de hierarquia e aparência de entidades: `EntityParent`, `CountChildren`, `GetChild`, `FindChild`, `PaintEntity`, `EntityColor`, `EntityAlpha`, `EntityShininess`, `EntityTexture`, `EntityBlend`, `EntityFX`, `EntityAutoFade`, `EntityOrder`.
14. Registra comandos de visibilidade e identificação: `HideEntity`, `ShowEntity`, `FreeEntity`, `NameEntity`, `EntityName`, `EntityClass`.
15. Retorna sem valor.

## Globais / estruturas / offsets
Nenhum acesso a globais ou estruturas mutáveis é observado no corpo da função. Os únicos valores usados são:
- literais de string de comando, nos endereços indicados no decompilado (`s_...`);
- ponteiros de função para handlers (`LAB_...` e `FUN_...`);
- o parâmetro `param_1`.

Não há offsets de estrutura acessados diretamente nesta função *(inferência: a estrutura de registro, se existir, é manipulada pelo callback, não por esta função)*.

## Chamadas importantes
- `(*param_1)(assinatura, handler)` para cada comando registrado.
- Handlers registrados incluem, entre outros:
  - `LAB_10009a10`, `LAB_10009c00`, `LAB_10009b60`, `LAB_10009bb0`, `LAB_10009c60`, `LAB_10009cc0`, `LAB_10009d20`, `LAB_10009d80`, `LAB_10009de0`, `LAB_10009e60`, `LAB_10009eb0`, `LAB_10009f10`, `LAB_10009f70`, `LAB_10009fc0`, `LAB_1001a170`, `LAB_1001a3c0`, `LAB_1000a050`, `LAB_1000a060`;
  - `FUN_1000a460`, `LAB_1000a070`, `LAB_1000a230`, `LAB_1000a5d0`, `LAB_1000a6f0`, `LAB_1000a790`, `LAB_1000a830`, `LAB_1000a8e0`, `LAB_1000a980`, `LAB_1000aa30`, `LAB_1000aad0`, `FUN_1000ab70`, `LAB_1000acf0`, `LAB_1000ad90`, `LAB_1000ae30`, `LAB_1000aed0`, `LAB_1000af20`, `LAB_1000af90`, `LAB_1000b100`, `LAB_1000b300`, `LAB_1000b420`, `LAB_1000b4f0`, `LAB_1000b590`, `LAB_1000b630`, `FUN_1000b760`, `LAB_1000b920`, `LAB_1000b9c0`;
  - `FUN_1000bc70`, `LAB_1000c230`, `LAB_10015230`, `FUN_1000ba60`, `FUN_1000c3a0`, `LAB_1000c530`, `LAB_1000c6f0`, `LAB_1000c8b0`, `LAB_1000ca70`, `LAB_1000ccc0`, `LAB_1000ce50`, `LAB_1000d250`, `LAB_1000d390`, `LAB_1000d700`, `LAB_1000d7e0`, `LAB_1000d930`, `LAB_1000dae0`, `LAB_1000dbc0`, `LAB_1000dce0`, `LAB_1000ddb0`, `LAB_1000de80`, `LAB_1000df50`, `LAB_1000e0f0`, `LAB_1000e1e0`, `FUN_1000e430`, `FUN_1000e5e0`, `LAB_1000e6e0`, `LAB_1000e2e0`, `LAB_1000e8d0`, `LAB_1000e8f0`, `FUN_1000e980`, `LAB_1000ea40`, `FUN_1000eab0`, `LAB_1000eb10`, `LAB_1000eb70`, `LAB_1000ec90`, `LAB_1000ecd0`, `LAB_1000ecf0`, `LAB_1000ed20`, `LAB_1000edc0`, `LAB_1000ee60`, `LAB_1000ef00`, `LAB_1000efa0`, `LAB_1000f040`, `LAB_1000f0e0`, `LAB_1000f1a0`, `LAB_1000f260`, `LAB_1000f320`, `LAB_1000f3e0`, `LAB_1000f4c0`, `LAB_1000f5a0`, `LAB_1000f680`;
  - `FUN_1000f6b0`, `LAB_1000f880`, `LAB_1000f960`, `LAB_1000fa50`, `LAB_1000fb50`, `LAB_1000fc40`, `LAB_1000fd20`, `LAB_1000ff00`, `LAB_1000fe10`, `LAB_10010000`, `LAB_100100e0`, `LAB_10010580`, `LAB_10010590`, `LAB_100105a0`, `LAB_10010d80`, `LAB_10010be0`, `LAB_10010ac0`, `LAB_10010a00`, `LAB_100105b0`, `LAB_100113e0`, `LAB_100113f0`, `LAB_10011400`, `LAB_10011410`, `LAB_10011420`, `LAB_10011430`, `LAB_10011440`, `LAB_10011450`, `LAB_10011460`, `LAB_10011470`;
  - `FUN_10011480`, `LAB_10011620`, `LAB_10011720`, `LAB_10011800`, `FUN_10011970`, `FUN_10011b10`, `FUN_10011cb0`, `LAB_10011ee0`, `LAB_10011ff0`, `LAB_10012100`, `LAB_10012210`, `FUN_10012680`, `LAB_10012850`, `LAB_10012970`, `LAB_10012a40`, `LAB_10012b40`, `FUN_10012c20`, `LAB_10012fc0`, `LAB_10012eb0`, `FUN_10012320`, `LAB_100124c0`, `FUN_100130d0`, `FUN_100132b0`, `LAB_100135d0`, `LAB_100136e0`, `LAB_100137f0`, `LAB_10013a90`, `LAB_10013d30`, `LAB_10013fd0`, `LAB_100140d0`, `LAB_100141e0`, `LAB_10014300`, `LAB_100144d0`, `LAB_100145e0`;
  - `LAB_100165c0`, `LAB_10016670`, `LAB_10016720`, `LAB_100167d0`, `LAB_100168e0`, `LAB_100169d0`, `LAB_10016b80`, `LAB_10016c50`, `LAB_10016f50`, `LAB_10017270`, `LAB_10017660`, `LAB_10017670`, `LAB_10017680`, `LAB_10017690`, `LAB_100176b0`, `LAB_10017780`, `LAB_100176e0`, `LAB_10017850`, `LAB_10017930`, `LAB_10017ad0`, `LAB_10017bb0`, `LAB_10017c50`, `LAB_10017d30`, `LAB_10017e30`, `LAB_10018b00`, `LAB_10017fa0`, `LAB_100180a0`, `LAB_10018190`, `LAB_10018280`, `LAB_10018370`, `LAB_10018460`, `LAB_10018550`, `LAB_10018640`, `LAB_10018730`, `LAB_10018820`, `LAB_10018910`, `LAB_10018a00`, `LAB_10018c70`, `LAB_10019000`, `LAB_10019330`, `LAB_10019430`, `LAB_10019530`, `LAB_10019630`, `LAB_10019720`, `LAB_100198a0`;
  - `LAB_10015320`, `LAB_10015430`, `LAB_10015540`, `LAB_100157f0`, `LAB_100156e0`, `LAB_10015940`, `LAB_10015a20`, `LAB_10015b00`, `LAB_10015be0`, `LAB_10014c20`, `LAB_10014dd0`, `LAB_10014e90`, `LAB_10014f50`, `LAB_10015cc0`, `LAB_10015e10`, `LAB_10015f10`, `LAB_10015ff0`, `LAB_100160d0`, `LAB_10016230`, `LAB_10016310`, `LAB_100163f0`, `LAB_100164d0`, `LAB_10014ad0`, `LAB_10014b70`, `LAB_100147d0`, `LAB_10019dd0`, `FUN_10019e90`, `FUN_10019fc0`.

## Pseudocódigo limpo

```c
void Register3DCommands(void (*registerCommand)(const char *signature, void *handler))
{
    registerCommand("LoaderMatrix file ext xx xy xz y...", &LAB_10009a10);
    registerCommand("HWMultiTex enable", &LAB_10009c00);
    registerCommand("_HWTexUnits", &LAB_10009b60);
    registerCommand("_GfxDriverCaps3D", &LAB_10009bb0);
    registerCommand("WBuffer enable", &LAB_10009c60);
    registerCommand("Dither enable", &LAB_10009cc0);
    registerCommand("AntiAlias enable", &LAB_10009d20);
    registerCommand("WireFrame enable", &LAB_10009d80);
    registerCommand("AmbientLight red green blue", &LAB_10009de0);

    registerCommand("ClearCollisions", &LAB_10009e60);
    registerCommand("Collisions source_type destination_type method response", &LAB_10009eb0);
    registerCommand("UpdateWorld elapsed_time", &LAB_10009f10);
    registerCommand("CaptureWorld", &LAB_10009f70);
    registerCommand("RenderWorld tween", &LAB_10009fc0);
    registerCommand("ClearWorld entities brushes textures", &LAB_1001a170);

    /* Texturas */
    registerCommand("_ActiveTextures", &LAB_1001a3c0);
    registerCommand("_TrisRendered", &LAB_1000a050);
    registerCommand("_Stats3D type", &LAB_1000a060);
    registerCommand("_CreateTexture width height flags", &FUN_1000a460);
    registerCommand("_LoadTexture file flags", &LAB_1000a070);
    registerCommand("_LoadAnimTexture file flags width height first_frame frame_count", &LAB_1000a230);
    registerCommand("FreeTexture texture", &LAB_1000a5d0);
    registerCommand("TextureBlend texture blend", &LAB_1000a6f0);
    registerCommand("TextureCoords texture coords", &LAB_1000a790);
    registerCommand("ScaleTexture texture u_scale v_scale", &LAB_1000a830);
    registerCommand("RotateTexture texture angle", &LAB_1000a8e0);
    registerCommand("PositionTexture texture u_offset v_offset", &LAB_1000a980);
    registerCommand("_TextureWidth texture", &LAB_1000aa30);
    registerCommand("_TextureHeight texture", &LAB_1000aad0);
    registerCommand("_TextureName texture", &FUN_1000ab70);
    registerCommand("SetCubeFace texture face", &LAB_1000acf0);
    registerCommand("SetCubeMode texture mode", &LAB_1000ad90);
    registerCommand("_TextureBuffer texture frame", &LAB_1000ae30);
    registerCommand("ClearTextureFilters", &LAB_1000aed0);
    registerCommand("TextureFilter match_text texture_flags", &LAB_1000af20);

    /* Brushes */
    registerCommand("_CreateBrush red green blue alpha", &LAB_1000af90);
    registerCommand("_LoadBrush file texture_flags u_scale v_scale", &LAB_1000b100);
    registerCommand("FreeBrush brush", &LAB_1000b300);
    registerCommand("BrushColor brush red green blue", &LAB_1000b420);
    registerCommand("BrushAlpha brush alpha", &LAB_1000b4f0);
    registerCommand("BrushShininess brush shininess", &LAB_1000b590);
    registerCommand("BrushTexture brush texture frame index", &LAB_1000b630);
    registerCommand("_GetBrushTexture brush index", &FUN_1000b760);
    registerCommand("BrushBlend brush blend", &LAB_1000b920);
    registerCommand("BrushFX brush fx", &LAB_1000b9c0);

    /* Meshes, superfícies, vértices e triângulos */
    registerCommand("_LoadMesh file parent", &FUN_1000bc70);
    registerCommand("_LoadAnimMesh file parent", &LAB_1000c230);
    registerCommand("_LoadAnimSeq entity file", &LAB_10015230);
    registerCommand("_CreateMesh parent", &FUN_1000ba60);
    registerCommand("_CreateCube parent", &FUN_1000c3a0);
    registerCommand("_CreateSphere segments parent", &LAB_1000c530);
    registerCommand("_CreateCylinder segments solid parent", &LAB_1000c6f0);
    registerCommand("_CreateCone segments solid open parent", &LAB_1000c8b0);
    registerCommand("_CopyMesh mesh parent", &LAB_1000ca70);
    registerCommand("ScaleMesh mesh x_scale y_scale z_scale", &LAB_1000ccc0);
    registerCommand("RotateMesh mesh pitch yaw roll", &LAB_1000ce50);
    registerCommand("PositionMesh mesh x y z", &LAB_1000d250);
    registerCommand("FitMesh mesh x y z width height depth", &LAB_1000d390);
    registerCommand("FlipMesh mesh", &LAB_1000d700);
    registerCommand("PaintMesh mesh brush", &LAB_1000d7e0);
    registerCommand("AddMesh source_mesh dest_mesh", &LAB_1000d930);
    registerCommand("UpdateNormals mesh", &LAB_1000dae0);
    registerCommand("LightMesh mesh red green blue range", &LAB_1000dbc0);
    registerCommand("_MeshWidth mesh", &LAB_1000dce0);
    registerCommand("_MeshHeight mesh", &LAB_1000ddb0);
    registerCommand("_MeshDepth mesh", &LAB_1000de80);
    registerCommand("_MeshesIntersect mesh_a mesh_b", &LAB_1000df50);
    registerCommand("_CountSurfaces mesh", &LAB_1000e0f0);
    registerCommand("_GetSurface mesh surface_index", &LAB_1000e1e0);
    registerCommand("_CreateSurface mesh brush", &FUN_1000e430);
    registerCommand("_GetSurfaceBrush surface", &FUN_1000e5e0);
    registerCommand("_GetEntityBrush entity", &LAB_1000e6e0);
    registerCommand("_FindSurface mesh brush", &LAB_1000e2e0);
    registerCommand("ClearSurface surface clear_vertices clear_triangles", &LAB_1000e8d0);
    registerCommand("PaintSurface surface brush", &LAB_1000e8f0);
    registerCommand("_AddVertex surface x y z u v w", &FUN_1000e980);
    registerCommand("_AddTriangle surface v0 v1 v2", &LAB_1000ea40);
    registerCommand("VertexCoords surface index x y z", &FUN_1000eab0);
    registerCommand("VertexNormal surface index nx ny nz", &LAB_1000eb10);
    registerCommand("VertexColor surface index red green blue alpha", &LAB_1000eb70);
    registerCommand("VertexTexCoords surface index u v w coord_set", &LAB_1000ec90);
    registerCommand("_CountVertices surface", &LAB_1000ecd0);
    registerCommand("_CountTriangles surface", &LAB_1000ecf0);
    registerCommand("_VertexX surface index", &LAB_1000ed20);
    registerCommand("_VertexY surface index", &LAB_1000edc0);
    registerCommand("_VertexZ surface index", &LAB_1000ee60);
    registerCommand("_VertexNX surface index", &LAB_1000ef00);
    registerCommand("_VertexNY surface index", &LAB_1000efa0);
    registerCommand("_VertexNZ surface index", &LAB_1000f040);
    registerCommand("_VertexRed surface index", &LAB_1000f0e0);
    registerCommand("_VertexGreen surface index", &LAB_1000f1a0);
    registerCommand("_VertexBlue surface index", &LAB_1000f260);
    registerCommand("_VertexAlpha surface index", &LAB_1000f320);
    registerCommand("_VertexU surface index coord_set", &LAB_1000f3e0);
    registerCommand("_VertexV surface index coord_set", &LAB_1000f4c0);
    registerCommand("_VertexW surface index coord_set", &LAB_1000f5a0);
    registerCommand("_TriangleVertex surface index vertex", &LAB_1000f680);

    /* Câmera, projeção e picking */
    registerCommand("_CreateCamera parent", &FUN_1000f6b0);
    registerCommand("CameraZoom camera zoom", &LAB_1000f880);
    registerCommand("CameraRange camera near far", &LAB_1000f960);
    registerCommand("CameraClsColor camera red green blue", &LAB_1000fa50);
    registerCommand("CameraClsMode camera cls_color cls_zbuffer", &LAB_1000fb50);
    registerCommand("CameraProjMode camera mode", &LAB_1000fc40);
    registerCommand("CameraViewport camera x y width height", &LAB_1000fd20);
    registerCommand("CameraFogColor camera red green blue", &LAB_1000ff00);
    registerCommand("CameraFogRange camera near far", &LAB_1000fe10);
    registerCommand("CameraFogMode camera mode", &LAB_10010000);
    registerCommand("CameraProject camera x y z", &LAB_100100e0);
    registerCommand("_ProjectedX", &LAB_10010580);
    registerCommand("_ProjectedY", &LAB_10010590);
    registerCommand("_ProjectedZ", &LAB_100105a0);
    registerCommand("_EntityInView entity camera", &LAB_10010d80);
    registerCommand("_EntityVisible src_entity dest_entity", &LAB_10010be0);
    registerCommand("_EntityPick entity range", &LAB_10010ac0);
    registerCommand("_LinePick x y z dx dy dz radius", &LAB_10010a00);
    registerCommand("_CameraPick camera viewport_x viewport_y", &LAB_100105b0);
    registerCommand("_PickedX", &LAB_100113e0);
    registerCommand("_PickedY", &LAB_100113f0);
    registerCommand("_PickedZ", &LAB_10011400);
    registerCommand("_PickedNX", &LAB_10011410);
    registerCommand("_PickedNY", &LAB_10011420);
    registerCommand("_PickedNZ", &LAB_10011430);
    registerCommand("_PickedTime", &LAB_10011440);
    registerCommand("_PickedEntity", &LAB_10011450);
    registerCommand("_PickedSurface", &LAB_10011460);
    registerCommand("_PickedTriangle", &LAB_10011470);

    /* Luzes, pivots, sprites, MD2, BSP, mirrors, planes, terrain, listener */
    registerCommand("_CreateLight type parent", &FUN_10011480);
    registerCommand("LightColor light red green blue", &LAB_10011620);
    registerCommand("LightRange light range", &LAB_10011720);
    registerCommand("LightConeAngles light inner_angle outer_angle", &LAB_10011800);
    registerCommand("_CreatePivot parent", &FUN_10011970);
    registerCommand("_CreateSprite parent", &FUN_10011b10);
    registerCommand("_LoadSprite file texture_flags", &FUN_10011cb0);
    registerCommand("RotateSprite sprite angle", &LAB_10011ee0);
    registerCommand("ScaleSprite sprite x_scale y_scale", &LAB_10011ff0);
    registerCommand("HandleSprite sprite x_handle y_handle", &LAB_10012100);
    registerCommand("SpriteViewMode sprite view_mode", &LAB_10012210);
    registerCommand("_LoadMD2 file parent", &FUN_10012680);
    registerCommand("AnimateMD2 md2 mode speed first_frame last_frame", &LAB_10012850);
    registerCommand("_MD2AnimTime md2", &LAB_10012970);
    registerCommand("_MD2AnimLength md2", &LAB_10012a40);
    registerCommand("_MD2Animating md2", &LAB_10012b40);
    registerCommand("_LoadBSP file gamma_adj parent", &FUN_10012c20);
    registerCommand("BSPLighting bsp use_lightmaps", &LAB_10012fc0);
    registerCommand("BSPAmbientLight bsp red green blue", &LAB_10012eb0);
    registerCommand("_CreateMirror parent", &FUN_10012320);
    registerCommand("_CreatePlane segments parent", &LAB_100124c0);
    registerCommand("_CreateTerrain grid_size parent", &FUN_100130d0);
    registerCommand("_LoadTerrain heightmap_file parent", &FUN_100132b0);
    registerCommand("TerrainDetail terrain detail_level", &LAB_100135d0);
    registerCommand("TerrainShading terrain enable", &LAB_100136e0);
    registerCommand("_TerrainX terrain world_x world_z", &LAB_100137f0);
    registerCommand("_TerrainY terrain world_x world_z", &LAB_10013a90);
    registerCommand("_TerrainZ terrain world_x world_z", &LAB_10013d30);
    registerCommand("_TerrainSize terrain", &LAB_10013fd0);
    registerCommand("_TerrainHeight terrain terrain_x terrain_z", &LAB_100140d0);
    registerCommand("ModifyTerrain terrain terrain_x terrain_z height", &LAB_100141e0);
    registerCommand("_CreateListener parent rolloff_factor", &LAB_10014300);
    registerCommand("_EmitSound sound entity", &LAB_100144d0);
    registerCommand("_CopyEntity entity parent", &LAB_100145e0);

    /* Entidades: transformação, animação, hierarquia e aparência */
    registerCommand("_EntityX entity global", &LAB_100165c0);
    registerCommand("_EntityY entity global", &LAB_10016670);
    registerCommand("_EntityZ entity global", &LAB_10016720);
    registerCommand("_EntityPitch entity global", &LAB_100167d0);
    registerCommand("_EntityYaw entity global", &LAB_100168e0);
    registerCommand("_EntityRoll entity global", &LAB_100169d0);
    registerCommand("_GetMatElement entity row column", &LAB_10016b80);
    registerCommand("TFormPoint x y z source_entity dest_entity", &LAB_10016c50);
    registerCommand("TFormVector x y z source_entity dest_entity", &LAB_10016f50);
    registerCommand("TFormNormal x y z source_entity dest_entity", &LAB_10017270);
    registerCommand("_TFormedX", &LAB_10017660);
    registerCommand("_TFormedY", &LAB_10017670);
    registerCommand("_TFormedZ", &LAB_10017680);
    registerCommand("_VectorYaw x y z", &LAB_10017690);
    registerCommand("_VectorPitch x y z", &LAB_100176b0);
    registerCommand("_DeltaPitch src_entity dest_entity", &LAB_10017780);
    registerCommand("_DeltaYaw src_entity dest_entity", &LAB_100176e0);
    registerCommand("ResetEntity entity", &LAB_10017850);
    registerCommand("EntityType entity collision_type", &LAB_10017930);
    registerCommand("EntityPickMode entity pick_geometry obscurer", &LAB_10017ad0);
    registerCommand("_GetParent entity", &LAB_10017bb0);
    registerCommand("_GetEntityType entity", &LAB_10017c50);
    registerCommand("EntityRadius entity x_radius y_radius", &LAB_10017d30);
    registerCommand("EntityBox entity x y z width height depth", &LAB_10017e30);
    registerCommand("_EntityDistance source_entity dest_entity", &LAB_10018b00);
    registerCommand("_EntityCollided entity type", &LAB_10017fa0);
    registerCommand("_CountCollisions entity", &LAB_100180a0);
    registerCommand("_CollisionX entity collision_index", &LAB_10018190);
    registerCommand("_CollisionY entity collision_index", &LAB_10018280);
    registerCommand("_CollisionZ entity collision_index", &LAB_10018370);
    registerCommand("_CollisionNX entity collision_index", &LAB_10018460);
    registerCommand("_CollisionNY entity collision_index", &LAB_10018550);
    registerCommand("_CollisionNZ entity collision_index", &LAB_10018640);
    registerCommand("_CollisionTime entity collision_index", &LAB_10018730);
    registerCommand("_CollisionEntity entity collision_index", &LAB_10018820);
    registerCommand("_CollisionSurface entity collision_index", &LAB_10018910);
    registerCommand("_CollisionTriangle entity collision_index", &LAB_10018a00);
    registerCommand("MoveEntity entity x y z", &LAB_10018c70);
    registerCommand("TurnEntity entity pitch yaw roll global", &LAB_10019000);
    registerCommand("TranslateEntity entity x y z global", &LAB_10019330);
    registerCommand("PositionEntity entity x y z global", &LAB_10019430);
    registerCommand("ScaleEntity entity x_scale y_scale z_scale global", &LAB_10019530);
    registerCommand("RotateEntity entity pitch yaw roll global", &LAB_10019630);
    registerCommand("PointEntity entity target roll", &LAB_10019720);
    registerCommand("AlignToVector entity vector_x vector_y vector_z axis rate", &LAB_100198a0);
    registerCommand("SetAnimTime entity time anim_seq", &LAB_10015320);
    registerCommand("Animate entity mode speed seq trans", &LAB_10015430);
    registerCommand("SetAnimKey entity frame pos key", &LAB_10015540);
    registerCommand("_AddAnimSeq entity length", &LAB_100157f0);
    registerCommand("_ExtractAnimSeq entity first_frame last_frame seq", &LAB_100156e0);
    registerCommand("_AnimSeq entity", &LAB_10015940);
    registerCommand("_AnimTime entity", &LAB_10015a20);
    registerCommand("_AnimLength entity", &LAB_10015b00);
    registerCommand("_Animating entity", &LAB_10015be0);
    registerCommand("EntityParent entity parent global", &LAB_10014c20);
    registerCommand("_CountChildren entity", &LAB_10014dd0);
    registerCommand("_GetChild entity index", &LAB_10014e90);
    registerCommand("_FindChild entity name", &LAB_10014f50);
    registerCommand("PaintEntity entity brush", &LAB_10015cc0);
    registerCommand("EntityColor entity red green blue", &LAB_10015e10);
    registerCommand("EntityAlpha entity alpha", &LAB_10015f10);
    registerCommand("EntityShininess entity shininess", &LAB_10015ff0);
    registerCommand("EntityTexture entity texture frame index", &LAB_100160d0);
    registerCommand("EntityBlend entity blend", &LAB_10016230);
    registerCommand("EntityFX entity fx", &LAB_10016310);
    registerCommand("EntityAutoFade entity near far", &LAB_100163f0);
    registerCommand("EntityOrder entity order", &LAB_100164d0);
    registerCommand("HideEntity entity", &LAB_10014ad0);
    registerCommand("ShowEntity entity", &LAB_10014b70);
    registerCommand("FreeEntity entity", &LAB_100147d0);
    registerCommand("NameEntity entity name", &LAB_10019dd0);
    registerCommand("_EntityName entity", &FUN_10019e90);
    registerCommand("_EntityClass entity", &FUN_10019fc0);

    return;
}
```

Observação: as assinaturas acima são reconstruídas a partir das strings do decompilado; parâmetros e nomes exatos podem variar *(inferência)*. A função em si apenas registra os comandos e não altera estado de jogo diretamente.