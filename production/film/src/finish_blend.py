"""Append the mix and muted independent takes to the 3D scene. Pack audio for transport."""
import bpy,os,csv
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
assert sc.frame_end==2880 and sc.frame_start==1 and len(sc.timeline_markers)==18
assert Path(bpy.data.filepath).samefile(root/'blender/一水长明.blend')
bpy.context.preferences.filepaths.save_version=0
print('Scenes',len(bpy.data.scenes),sc.name,flush=True)
marks=sorted(sc.timeline_markers,key=lambda m:m.frame)
for i,marker in enumerate(marks):
    sc.frame_set(marker.frame)
    assert sc.camera==marker.camera,(i,sc.camera,marker.camera)
    print(marker.name,sc.frame_current,'camera checked')
sc.frame_set(2424)
ruin=next(o for o in sc.objects if o.get('era')==2)
assert not ruin.hide_viewport and not ruin.hide_render
assert (ruin.matrix_world.translation-ruin.location).length<.01
sc.frame_set(1273)
assert ruin.hide_viewport and ruin.hide_render
vse=sc.sequence_editor_create()
for strip in list(vse.strips):
    if strip.type=='SOUND' and strip.name.startswith('一水长明'):vse.strips.remove(strip)
for idx,(title,path) in enumerate([('正片混音','voice/MIX.wav'),('普通话旁白','voice/DX.wav'),('配乐与环境声','sound/ME.wav')]):
    p=root/path
    st=vse.strips.new_sound('一水长明 · '+title,str(p),idx+1,1)
    st.mute=idx!=0
    st.sound.filepath=bpy.path.relpath(str(p))
    assert st.frame_final_duration==2880,st.frame_final_duration
    st.show_waveform=True
sc.render.use_sequencer=False
sc.sync_mode='AUDIO_SYNC'
for x in list(bpy.data.texts):
    if x.name.startswith('旁白台本'):bpy.data.texts.remove(x)
doc=bpy.data.texts.new('旁白台本 · 一水长明')
doc.write('声音为合成，普通话男声。第 1 轨为正片混音，另外两轨为静音的人声与音乐环境分轨。\n\n')
with (root/'voice/timeline.tsv').open() as f:
    for cue in csv.DictReader(f,delimiter='\t'):
        doc.write('第 %04d 帧    %s\n'%(1+round(float(cue['in_s'])*24),cue['text']))
bpy.ops.file.pack_all()
assert all(st.sound.packed_file for st in vse.strips if st.type=='SOUND')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            if space.shading.type=='SOLID':space.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Cameras, visibility and audio OK',flush=True)
