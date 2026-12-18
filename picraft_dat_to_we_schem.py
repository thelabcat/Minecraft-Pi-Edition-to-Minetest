#Convert MCPi picraft block list to Minetest WorldEdit schematic file
#S.D.G.

"""
In both games, up is +Y
In Minetest, North is +Z and East is +X
In Minecraft, North is -Z and East is +X
"""

from block_table import ID_TO_NAME, TRANSLATE
from picraft import *
import pickle

def prompt_vector(prompt):
    x, y, z = (int(part) for part in input(prompt).split(","))
    return Vector(x, y, z)

#picraft lists are ordered zxy by default

in_fn=input("Enter path to dat file: ")
if in_fn[-4:]!=".dat":
    in_fn+=".dat"
print("Reading...")
with open(in_fn, "rb") as f:
    blocklist=pickle.load(f)
    try:
        startvec=pickle.load(f)
        stopvec=pickle.load(f)
        veclist=vector_range(startvec, stopvec)
    except EOFError:
        veclist = None

if veclist is None:
    veclist=""
    while len(veclist)!=len(blocklist):
        startvec=prompt_vector("Enter x, y, z of lowest value corner in Minecraft: ")
        stopvec=prompt_vector("Enter x, y, z of highest value corner in Minecraft: ")
        veclist=vector_range(startvec, stopvec)
        if len(veclist)!=len(blocklist):
            print("Size mismatch: Vector range is length", len(veclist), "while block list is length", len(blocklist))

out_fn=input("Enter path to .we output file: ")
if out_fn[-3:]!=".we":
    out_fn+=".we"



print("Start vector is", startvec)
print("Stop vector is", stopvec)
offsetvec=prompt_vector("Enter x, y, z of desired offset from 0 in Minetest: ")

"""
WorldEdit schematic files (*.we) look like this:

5:r1="default:stone";return \
{{x=0,y=0,z=0,name=r1},\
{x=0,y=1,z=0,name=r1},\
{x=0,y=2,z=0,name="default:dirt_with_grass",param2=999}}
"""

print("Converting to WorldEdit schematic...")
entries = []

unsupported=[]
for block, vec in zip(blocklist, veclist):
    if block.id==0:
        continue
    try:
        lookup=TRANSLATE[ID_TO_NAME[block.id]]
    except KeyError:
        if block not in unsupported:
            print(block, "not supported")
            unsupported.append(block)
        continue
    param2=0
    if type(lookup)==str:
        name=lookup
    elif type(lookup[block.data%len(lookup)])==str:
        try:
            name=lookup[block.data%len(lookup)]
        except IndexError:
            print(lookup, block)
            name=lookup[0]
    else:
        try:
            name, param2=lookup[block.data%len(lookup)]
        except IndexError:
            print(lookup, block)
            name, param2=lookup[0]
    if name=="default:air":
        continue
    entries.append(f'{{x={vec.x + offsetvec.x},y={vec.y + offsetvec.y},z={-vec.z + offsetvec.z},name="{name}",param2={param2}}}')

we_text = f'5:r1="default:stone";return {{{",".join(entries)}}}'

with open(out_fn, "w") as f:
    f.write(we_text)
print("Done!")
