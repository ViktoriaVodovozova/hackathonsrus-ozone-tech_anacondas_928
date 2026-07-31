import trimesh
from smart_sorter.geometry.classifier import GeometryClassifier

def test_box_is_not_circular(tmp_path):
    p=tmp_path/'box.stl'; trimesh.creation.box((100,80,60)).export(p)
    r=GeometryClassifier().classify(p)
    assert r.category_code=='ACCEPT'
    assert r.section_count>0

def test_cylinder_is_repack(tmp_path):
    p=tmp_path/'cylinder.stl'; trimesh.creation.cylinder(radius=30,height=100,sections=64).export(p)
    r=GeometryClassifier().classify(p)
    assert r.category_code=='REPACK'
    assert r.has_circular_section

def test_oversize_has_priority(tmp_path):
    p=tmp_path/'large_cylinder.stl'; trimesh.creation.cylinder(radius=200,height=480,sections=64).export(p)
    r=GeometryClassifier().classify(p)
    assert r.category_code=='OVERSIZE'
