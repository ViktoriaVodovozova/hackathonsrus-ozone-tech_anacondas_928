import pytest
from smart_sorter.geometry.classifier import GeometryClassifier

def test_strict_dimension_boundaries():
    c=GeometryClassifier()
    assert c.check_dimensions((100,100,100))[0]
    assert not c.check_dimensions((10,100,100))[0]
    assert not c.check_dimensions((450,100,100))[0]
    assert not c.check_dimensions((449,320,100))[0]
    assert c.check_dimensions((449.999,319.999,11))[0]

def test_rule_priority():
    assert GeometryClassifier.decision(False,True)[0]=='OVERSIZE'
    assert GeometryClassifier.decision(True,True)[0]=='REPACK'
    assert GeometryClassifier.decision(True,False)[0]=='ACCEPT'
