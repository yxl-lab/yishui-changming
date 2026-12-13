"""Run inside Blender with --background --factory-startup --python studio/build.py"""
import os,sys,time,bpy
from pathlib import Path
START=time.time()
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE))
from ensemble import *
from distance import scenery,nameplates
from scenery import grounds,decorate,treeset
OUT=Path(os.environ.get('YMY_OUTPUT',str(HERE.parent)))
OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
palette()
sc=bpy.context.scene
sc.name='圆明三园 · 秋日盛景'
sc.unit_settings.system='NONE'
landscape=collection('甲　山形水系与展台')
terrain(landscape)
print('Terrain',time.time()-START,flush=True)
arch=collection('乙　十一景组 ｜ 亭台楼阁')
for func in [fuhai,jiuzhou,changchun,qichun]:func(arch)
print('Palaces',time.time()-START,flush=True)
nameplates()
scenery(landscape)
grounds(landscape)
decorate(landscape)
treeset(collection('丙　园林植栽 ｜ 七类乔木'))
print('Planting',time.time()-START,flush=True)
lightcol=collection('丁　天光与取景')
world=bpy.data.worlds.new('天光 · 晴秋')
sc.world=world
world.color=(.29,.27,.23)
if not world.use_nodes:world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.59,.76,1,1)
bg.inputs['Strength'].default_value=.62
l=bpy.data.lights.new('斜阳','SUN');l.energy=3.9
l.angle=.135
l.color=(1.,.843,.632)
sun=bpy.data.objects.new('斜阳 · 西南',l);lightcol.objects.link(sun)
sun.location=(-200,-107,196)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.hide_set(True)
CAMS=[]
def view(name,eye,target,lens=47,ortho=0):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data)
    lightcol.objects.link(cam)
    data.clip_end=4000
    data.clip_start=.35
    data.lens=lens
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    data.passepartout_alpha=1
    cam.location=eye
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.hide_set(True)
    CAMS.append(cam)
    mark=sc.timeline_markers.new(name,frame=len(CAMS))
    mark.camera=cam
    return cam
view('01　圆明三园 · 鸟瞰',(92,-735,735),(0,0,1),ortho=555)
view('02　福海 · 蓬岛瑶台',(-41,-130,64),(1,23,6.3),43)
view('03　方壶胜境 · 金阙临波',(66,-43,41),(39,65,6),43)
view('04　西洋楼 · 大水法',(201,44,30),(183,110,7.2),45)
view('05　长春园 · 海岳开襟',(193,-57,48),(161,27,6.3),46)
view('06　前湖 · 九洲清晏',(-158,-159,73),(-147,-37,4),46)
view('07　绮春园 · 鉴碧亭',(65,-158,35),(101,-101,3.3),38)
view('08　圆明三园 · 平面图',(0,-.001,700),(0,0,0),ortho=573)
view('09　蓬岛瑶台 · 临水望阁',(-21,-69,18),(-3,8,4.6),42)
view('10　西洋楼 · 海晏堂',(122,56,26),(139,111,7),43)
sc.frame_start=1;sc.frame_end=len(CAMS);sc.frame_set(1);sc.camera=CAMS[0]
sc.render.engine='CYCLES'
sc.render.resolution_x=2240;sc.render.resolution_y=1280
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//预览/圆明园_'
sc.cycles.samples=16
sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.06
sc.cycles.sample_clamp_indirect=4.0
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.2
sc.cycles.device='CPU' if os.environ.get('YMY_CPU') or sys.platform!='darwin' else 'GPU'
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_start=.18;sp.clip_end=4000
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO';sp.shading.studio_light='paint.sl'
            sp.shading.show_cavity=True;sp.shading.cavity_type='SCREEN'
            sp.shading.curvature_ridge_factor=1.15
            sp.shading.curvature_valley_factor=1.1
            sp.shading.show_object_outline=False
            sp.shading.background_type='WORLD'
            sp.overlay.show_overlays=False;sp.show_gizmo=False
            r=sp.region_3d
            r.view_location=(0,0,0);r.view_distance=377
            r.view_rotation=CAMS[0].rotation_euler.to_quaternion()
            r.view_perspective='ORTHO'
            if screen.name.startswith('Layout'):
                r.view_perspective='CAMERA'
                r.view_camera_zoom=8.0
note=bpy.data.texts.new('导览 ｜ 圆明三园')
note.write('''圆明三园  ·  秋日盛景
清代园林意象沙盘  /  Blender 5.3
以福海、九洲、长春园和绮春园的代表景观构成微缩群像。
并非特定年份的测绘复原。建筑尺度、方位与园路按画面需要作了取舍。
海晏堂正立面由西转南，与远瀛观并置。

时间轴的第 1 至 10 帧对应十个固定机位。按左右方向键逐一切换。
按 F12 可重新渲染当前视角。可在右上角的场景集合里按景区选取建筑。
副本使用共享网格，编辑单独副本前可先将其网格设为单用户。
'''+ '\n'.join(cam.name for cam in CAMS))
sc['作品']='圆明园 · 秋日盛景'
sc['说明']='历史题材的艺术化微缩沙盘，地形和建筑比例经过重组。'
for i,c in enumerate([landscape,arch,lightcol]):c.color_tag=['COLOR_05','COLOR_02','COLOR_04'][i]
for i,c in enumerate(arch.children):c.color_tag='COLOR_0'+str((i//2)%8+1)
print('Model',len(bpy.data.objects),'objects',sum(len(m.polygons) for m in bpy.data.meshes),'unique mesh faces',time.time()-START,flush=True)
bpy.context.preferences.filepaths.save_version=1
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'圆明园·秋日盛景.blend'),compress=True)
print('Saved',time.time()-START,flush=True)
