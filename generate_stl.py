from pathlib import Path

out_dir = Path("data/raw/stl_models")
out_dir.mkdir(parents=True, exist_ok=True)

def write_stl(path, vertices, faces):
    with open(path, "w") as f:
        f.write("solid object\n")
        for face in faces:
            v0, v1, v2 = vertices[face[0]], vertices[face[1]], vertices[face[2]]
            f.write(f"  facet normal 0 0 0\n")
            f.write(f"    outer loop\n")
            f.write(f"      vertex {v0[0]} {v0[1]} {v0[2]}\n")
            f.write(f"      vertex {v1[0]} {v1[1]} {v1[2]}\n")
            f.write(f"      vertex {v2[0]} {v2[1]} {v2[2]}\n")
            f.write(f"    endloop\n")
            f.write(f"  endfacet\n")
        f.write("endsolid object\n")

# 1. Большая коробка – OVERSIZE (зона C)
b, h, d = 460/2, 350/2, 330/2
box_vertices = [(-b,-h,-d), (b,-h,-d), (b,-h,d), (-b,-h,d),
                (-b,h,-d), (b,h,-d), (b,h,d), (-b,h,d)]
box_faces = [[0,1,2],[0,2,3],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[2,3,7],[2,7,6],[0,3,7],[0,7,4],[1,2,6],[1,6,5]]
write_stl(out_dir / "test_big_box.stl", box_vertices, box_faces)

# 2. Маленькая коробка – ACCEPT (зона B)
b, h, d = 100/2, 80/2, 60/2
small_vertices = [(-b,-h,-d), (b,-h,-d), (b,-h,d), (-b,-h,d),
                  (-b,h,-d), (b,h,-d), (b,h,d), (-b,h,d)]
write_stl(out_dir / "test_small_box.stl", small_vertices, box_faces)

# 3. Цилиндр – REPACK (зона D)
import math
r, height, slices = 30, 100, 48
cyl = []
for i in range(slices):
    a = 2*math.pi*i/slices
    cyl.append((r*math.cos(a), r*math.sin(a), -height/2))
for i in range(slices):
    a = 2*math.pi*i/slices
    cyl.append((r*math.cos(a), r*math.sin(a), height/2))
cyl.append((0,0,-height/2))
cyl.append((0,0,height/2))
faces = [[2*slices,i,(i+1)%slices] for i in range(slices)]
faces += [[2*slices+1, slices+(i+1)%slices, slices+i] for i in range(slices)]
for i in range(slices):
    nxt = (i+1)%slices
    faces.append([i, slices+i, slices+nxt])
    faces.append([i, slices+nxt, nxt])
write_stl(out_dir / "test_cylinder.stl", cyl, faces)

print("Файлы созданы в data/raw/stl_models/")
