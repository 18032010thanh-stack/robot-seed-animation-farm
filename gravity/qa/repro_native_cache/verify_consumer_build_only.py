"""Actual frame8098 integration build only; require reuse of existing native cache."""
import bpy
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import build_scene
import native_room_cache

origin=ROOT/'outputs/native-room-cache'/native_room_cache.TRANSITION_ORIGIN/'manifest.json'
assert origin.is_file(), 'Existing origin cache required; do not bake a replacement'
cfg=json.loads((ROOT/'render_config.json').read_text())
metadata=native_room_cache.ensure_room_cache(cfg,build_scene.background_builder(cfg))
assert metadata['cache_hit'] and metadata['cache_identity']==native_room_cache.TRANSITION_ORIGIN
assert metadata['cache_reused_via_consumer_transition']
s,stats=build_scene.build(8098,cfg,room_cache=metadata)
planes=[o for o in s.objects if o.get('native_room_cache_plane')]
assert len(planes)==1 and not s.render.film_transparent and not s.render.use_compositing and not s.use_nodes
quad=planes[0]
assert [list(v.co) for v in quad.data.vertices]==[[-480,270,.5],[1440,270,.5],[1440,-810,.5],[-480,-810,.5]]
report={'frame':8098,'status':'BUILD_ONLY_INTEGRATION_NO_RENDER',
        'source_sha256':build_scene.source_id(True),'cache_hit':metadata['cache_hit'],
        'cache_identity':metadata['cache_identity'],'cache_sha256':metadata['cache_sha256'],
        'consumer_transition':metadata['consumer_transition'],'native_room_cache_planes':len(planes),
        'film_transparent':s.render.film_transparent,'compositor':s.use_nodes,
        'stats':stats,'room_rerendered':False,'render_operator_called':False}
path=ROOT/'qa/native_cache_consumer_build.json';path.write_text(json.dumps(report,indent=2)+'\n')
print('NATIVE_CONSUMER_BUILD '+json.dumps(report),flush=True)
