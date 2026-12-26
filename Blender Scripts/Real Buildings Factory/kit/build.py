"""Kit way 3, runs inside Blender: form.json (clean plan) + the parts kit -> building and pictures.
blender -b --python kit/build.py -- <id> [quick] [gpu]
core.py = materials, parts, windows, rain;  forms.py = porches, shops, roofs, domes, towers;  recipe_*.py = one file per kind of building;  finish.py = saving and pictures"""
import os; HERE = os.path.dirname(os.path.abspath(__file__))
def part(n): exec(compile(open(f'{HERE}/{n}.py', encoding='utf-8').read(), f'{HERE}/{n}.py', 'exec'), globals())
part('core'); part('forms'); part('recipe_' + F.get('recipe', 'block')); part('finish')
