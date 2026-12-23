"""Mede um GLB com o trimesh, na pose de repouso. Só leitura."""

import sys

import trimesh

scene = trimesh.load_scene(sys.argv[1], process=False)
if not scene.geometry:
    sys.exit("O arquivo não tem malha.")
width, height, depth = scene.extents
used = [scene.geometry[scene.graph[node][1]] for node in scene.graph.nodes_geometry]
triangles = sum(len(mesh.faces) for mesh in used)
open_parts = []
for name, mesh in scene.geometry.items():
    # UV e normal duplicam vértices, então solda por posição antes de procurar buracos.
    solid = trimesh.Trimesh(mesh.vertices, mesh.faces, process=False)
    solid.merge_vertices()
    if not solid.is_watertight:
        open_parts.append(name)
print("\n MEDIDAS (trimesh)")
print(f" Tamanho: {width:.2f} × {height:.2f} × {depth:.2f} m (largura × altura × profundidade)")
print(f" Base em y = {scene.bounds[0][1]:.3f} m")
print(f" Triângulos: {triangles} em {len(used)} partes")
print(f" Partes com malha aberta: {len(open_parts)} de {len(scene.geometry)}")
if open_parts:
    print("   " + ", ".join(open_parts[:10]) + (" ..." if len(open_parts) > 10 else ""))
