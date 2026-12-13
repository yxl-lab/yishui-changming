"""Optional batch for the saved camera bookmarks, with no preference changes on disk."""
import bpy,os,sys,time
from pathlib import Path
sc=bpy.context.scene
out=Path(os.environ.get('YMY_OUTPUT',str(Path(bpy.data.filepath).parent/'预览')))
out.mkdir(exist_ok=True,parents=True)
p=bpy.context.preferences.addons['cycles'].preferences
if sys.platform=='darwin' and not os.environ.get('YMY_CPU'):
    p.compute_device_type='METAL'
    p.get_devices()
    for device in p.devices:device.use=(device.type=='METAL')
    sc.cycles.device='GPU'
else:sc.cycles.device='CPU'
sc.render.resolution_x=int(os.environ.get('YMY_WIDTH',2240))
sc.render.resolution_y=int(sc.render.resolution_x*4/7)
sc.cycles.samples=int(os.environ.get('YMY_SAMPLES',16))
sc.cycles.adaptive_min_samples=min(4,sc.cycles.samples)
sc.render.use_persistent_data=True
for idx in os.environ.get('YMY_VIEWS','1,2,3,4,5').split(','):
    sc.frame_set(int(idx))
    sc.camera=next(m.camera for m in sc.timeline_markers if m.frame==int(idx))
    sc.render.filepath=str(out/(sc.camera.name+'.png'))
    print('Rendering',sc.camera.name,time.ctime(),flush=True)
    bpy.ops.render.render(write_still=True)
