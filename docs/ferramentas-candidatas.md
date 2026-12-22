# Ferramentas candidatas para a Forja

Pesquisa de 22/12/2026. Nada desta lista está instalado nem foi testado aqui. Estrelas conferidas no GitHub nesse dia.

## Recomendadas, na ordem

1. **[glTF-Validator](https://github.com/KhronosGroup/glTF-Validator)** (506 estrelas, Apache 2.0): valida todo GLB; é a dependência que falta nos testes da Forja 3D. Uso: `gltf_validator modelo.glb`, ou pacote npm `gltf-validator`.
2. **[glTF-Transform](https://github.com/donmccurdy/glTF-Transform)** (2.203, MIT): inspeciona e edita GLB por script. Uso: `npx @gltf-transform/cli inspect modelo.glb`. Candidato a substituir os `agrupar.gd` manuais, a testar.
3. **[trimesh](https://github.com/mikedh/trimesh)** (3.782, MIT): mede tamanho, malha aberta e triângulos em Python. Só para inspecionar; ida e volta com animação não foi testada.
4. **[odiff](https://github.com/dmtrKovalenko/odiff)** (3.329, MIT): compara prints antes e depois. Uso: `npx odiff-bin antes.png depois.png dif.png`. Exige câmera e luz fixas.
5. **[blender-skills](https://github.com/EL4CTEO/blender-skills)** (7.074, MIT): 28 skills e 45 ferramentas para Blender em segundo plano, incluindo redirecionar animação, densidade de pixel e checagem de exportação. Pede Blender 5.2 LTS ou 5.3; este PC tem 5.1.2. Pegar só as skills necessárias e fixar o commit.
6. **[blockbench-mcp-plugin](https://github.com/jasonjgardner/blockbench-mcp-plugin)** (688, GPL 3.0): cria, valida e renderiza `.bbmodel` sem abrir o Blockbench. Não encontramos exportação GLB sem janela. Fixar o commit no npx.
7. **[rembg](https://github.com/danielgatis/rembg)** (26.320, código MIT): recorta fundo de imagem de IA antes do alinhador. Pede Python 3.12 ou mais novo. O modelo padrão, `bria-rmbg`, exige licença paga para uso comercial: sempre escolher outro com `-m` e conferir a licença dele.
8. **[jsfxr](https://github.com/chr15m/jsfxr)** (536 segundo a pesquisa, Unlicense) com **[ffmpeg-normalize](https://github.com/slhck/ffmpeg-normalize)** (1.554, MIT): gera efeitos sonoros retrô por JSON e nivela o volume.

## Úteis para uso à mão

- **[Pixelorama](https://github.com/Orama-Interactive/Pixelorama)** (11.522, MIT): editor de pixel art com exportação por comando.
- **[Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app)** (3.948, código MIT, animações CC0): tipo Mixamo, no navegador, entra e sai GLB.
- **[Laigter](https://github.com/azagaya/laigter)** (1.454, GPL 3.0): mapa de normal a partir de sprite.

## Blender

Padrão:

```powershell
blender --background --factory-startup --python-exit-code 1 --python script.py -- args
```

Dá para repetir, versionar e não abre porta. MCP só para sessão ao vivo com o Blender aberto; preferir o [oficial da Blender Lab](https://projects.blender.org/lab/blender_mcp). O [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) (40.641, GPL 3.0) envia telemetria por padrão segundo a pesquisa; `DISABLE_TELEMETRY=true` desliga. Os dois executam código com o seu usuário.

## Evitar

- **Hunyuan3D 2 e 2.1:** a licença exclui União Europeia, Reino Unido e Coreia do Sul, ruim para jogo vendido no mundo todo.
- **IA que gera 3D em geral (TRELLIS, TripoSR):** malha densa e orgânica, não blocos com pixel limpo. Serve no máximo de referência.
- **Real-ESRGAN e Upscayl:** borram pixel art.
- **gltfpack com opções padrão:** usa quantização que não aparece na lista de extensões suportadas do importador do Godot 4.7. Usar `-noq` e nunca `-c`.
