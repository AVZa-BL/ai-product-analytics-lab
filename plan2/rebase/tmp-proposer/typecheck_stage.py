from analyst_iv.proposers import Request, text_block

ok_mapping = Request(stage="mapping", system="s", content=(text_block("x"),), schema={})
ok_draft = Request(stage="draft", system="s", content=(text_block("x"),), schema={})
bad_premise = Request(stage="premise", system="s", content=(text_block("x"),), schema={})
bad_map = Request(stage="map", system="s", content=(text_block("x"),), schema={})
