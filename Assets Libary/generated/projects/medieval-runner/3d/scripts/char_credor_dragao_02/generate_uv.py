"""UV do dragão leve: 32 px/m no corpo, como o 01, e o dobro na cabeça."""
from pathlib import Path
import sys

for _root in Path(__file__).resolve().parents:
    if (_root / 'Tools' / '__init__.py').is_file():
        sys.path.insert(0, str(_root))
        break

from Tools.recipe_context import recipe_paths
from Tools import uv_packer
from Tools.uv_builder import UVBuilder


def _fileiras(items, width, height, base=uv_packer._place_shelf):
    """Fileiras por altura: com milhares de blocos, cabe na metade da imagem."""
    return base(sorted(items, key=lambda i: (-i.height, -i.width)), width, height)


def _confere(items):
    """A mesma conferência de sobreposição da Forja, por varredura em u em vez de par a par."""
    import numpy as np
    dono = np.zeros((max(i.v + i.height for i in items), max(i.u + i.width for i in items)), bool)
    for i in items:
        pedaco = dono[i.v:i.v + i.height, i.u:i.u + i.width]
        if pedaco.any():
            raise AssertionError(f"UV sobreposto em '{i.name}'")
        pedaco[:] = True


uv_packer.PACKERS['shelf'] = _fileiras
uv_packer.BoxUVPacker._verify_no_overlap = staticmethod(_confere)

if __name__ == '__main__':
    uv = UVBuilder(recipe_paths(__file__).model, uv_scale=2, island_padding=1, packer="shelf", max_size=2048,
                   require_integer_uvs=False).clear()
    for junta in ('Cabeca', 'Mandibula', 'Palpebra*'):
        uv.rule(parent=junta, density=4)
    uv.save(verbose=True)
