# turns 'c57' into the camera with that number from the Blender model
import sys,json
C=json.load(open('../SourceFiles/Layout/cameras.json'))
for a in sys.argv[1:]:
    if a[0]=='c' and a[1:].isdigit(): k=C[a[1:].zfill(2)]; print(f"{a}|{','.join(map(str,k['e']))}|{','.join(map(str,k['t']))}|{k['f']}")
    else: print(a)
