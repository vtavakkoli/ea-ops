from benchmarks.impact_truth import evaluate

def test_independent_outage_contract():
    rows={(r["case"],r["policy"]):r for r in evaluate()}
    assert rows["implementation_outage","typed"]["recall"]==1
    assert rows["implementation_outage","undirected"]["fp"]==1
    assert rows["implementation_outage","typed_2hop"]["fn"]==1
    assert rows["ownership_handoff","change_aware"]["fn"]==1
    assert rows["data_unavailable","typed"]["recall"]==1

def test_heterogeneous(tmp_path):
    from benchmarks.heterogeneous import generate
    result=generate(tmp_path/"model",100)
    assert result["objects"]==100
    assert result["relationships"]==200
    assert len(result["types"])==8
    assert len(result["relationship_types"])>=4
