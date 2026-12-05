from eaops.exchange import import_exchange

def test_semantic_exchange_import(tmp_path):
    source=tmp_path/"model.xml"
    source.write_text("""<model xmlns="http://www.opengroup.org/xsd/archimate/3.0/"
        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" identifier="m">
        <name>Public-format fixture</name><elements>
        <element identifier="a" xsi:type="ApplicationComponent"><name>A</name></element>
        <element identifier="b" xsi:type="ApplicationComponent"><name>B</name></element>
        </elements><relationships>
        <relationship identifier="r" xsi:type="Association" source="a" target="b"/>
        </relationships></model>""",encoding="utf-8")
    result=import_exchange(source,tmp_path/"out")
    assert result["input_elements"]==result["output_elements"]==2
    assert result["input_relationships"]==result["output_relationships"]==1
    assert not [i for i in result["issues"] if i["severity"]=="error"]

def test_exchange_junction_normalization(tmp_path):
    from eaops.core import load_repository
    source=tmp_path/"junction.xml"
    source.write_text("""<model xmlns="http://www.opengroup.org/xsd/archimate/3.0/"
        xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" identifier="m">
        <elements><element identifier="a" xsi:type="AndJunction"><name>And</name></element>
        <element identifier="b" xsi:type="OrJunction"><name>Or</name></element></elements></model>""",encoding="utf-8")
    result=import_exchange(source,tmp_path/"out")
    assert len(result["normalized_junctions"])==2
    repo=load_repository(tmp_path/"out")
    assert repo.objects["a"]["type"]=="Junction"
    assert repo.objects["a"]["properties"]["junctionType"]=="and"
    assert repo.objects["b"]["properties"]["junctionType"]=="or"
    assert not [i for i in result["issues"] if i["severity"]=="error"]
