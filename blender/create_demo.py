"""Create a polished, fully procedural underwater 3D short. MP4 is the only deliverable."""
import argparse, math, os, sys
import bpy
from mathutils import Vector

def args():
    av=sys.argv
    av=av[av.index("--")+1:] if "--" in av else []
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",default="output")
    return p.parse_args(av)

def mat(name,color,metallic=0.0,rough=0.42):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Metallic"].default_value=metallic
    bs.inputs["Roughness"].default_value=rough
    return m

def smooth(o):
    if o.type=="MESH":
        for p in o.data.polygons: p.use_smooth=True
    return o

def uv(name,loc,scale,ma,seg=32,rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    smooth(o)
    if ma:o.data.materials.append(ma)
    return o

def cone(name,loc,radius,depth,ma,rotation=(0,0,0),vertices=32):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=radius,radius2=0,depth=depth,location=loc,rotation=rotation)
    o=bpy.context.object;o.name=name
    if ma:o.data.materials.append(ma)
    return o

def curve_obj(name,points,bevel,ma):
    c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.bevel_depth=bevel;c.bevel_resolution=3
    s=c.splines.new("BEZIER");s.bezier_points.add(len(points)-1)
    for b,co in zip(s.bezier_points,points):
        b.co=co;b.handle_left_type="AUTO";b.handle_right_type="AUTO"
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(ma)
    return o

def parent_to(o,parent):
    o.parent=parent
    return o

def key(o,frame,loc=None,rot=None):
    if loc is not None:o.location=loc;o.keyframe_insert(data_path="location",frame=frame)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert(data_path="rotation_euler",frame=frame)

def look(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()

def build(out):
    os.makedirs(out,exist_ok=True)
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    # Rich, cinematic underwater palette
    deep=mat("Deep ocean",(.008,.075,.16),rough=.3)
    sand=mat("Pearl sand",(.72,.55,.31))
    coral1=mat("Coral - warm pink",(.95,.18,.22))
    coral2=mat("Coral - turquoise",(.04,.62,.58))
    coral3=mat("Coral - golden",(.98,.48,.08))
    orange=mat("Hero fish - sunset orange",(1.0,.22,.035),rough=.28)
    gold=mat("Fish fin gold",(1.0,.57,.08),rough=.32)
    cream=mat("Fish belly",(1.0,.78,.48))
    white=mat("Eye porcelain",(1,.96,.84),rough=.2)
    black=mat("Eye pupil",(.006,.012,.025),rough=.12)
    stripe=mat("Fish markings",(.13,.22,.32))
    aqua=mat("Bubbles",(.24,.82,.95),metallic=.25,rough=.12)
    green=mat("Sea plants",(.025,.32,.20))
    # Seafloor and backdrop
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-2.15))
    floor=bpy.context.object;floor.name="Soft sandy seabed";floor.data.materials.append(sand)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,8,8),rotation=(math.radians(90),0,0))
    back=bpy.context.object;back.name="Ocean backdrop";back.data.materials.append(deep)
    # gentle seabed mounds
    for i,(x,y,s) in enumerate([(-7,1,2.2),(-3,2,1.5),(4,2,2.1),(8,0,2.5)]):
        uv("Sand dune %02d"%i,(x,y,-2.3),(s,s*.7,.55),sand)
    # Sea plants: curved stems and leaf clusters
    for i,x in enumerate([-8,-6,-2,3,6,8]):
        for j in range(3):
            xx=x+j*.28
            h=1.7+.45*((i+j)%3)
            stem=curve_obj("Sea grass",[(xx,1.3,-2),(xx-.25,1.25,-1.2),(xx+.18,1.2,-.35),(xx+.35,1.15,h-2)],.055,green)
            for k in range(2):
                leaf=uv("Sea leaf",(xx+(-.25 if k==0 else .25),1.15,-1.0+k*.48),(.12,.055,.42),green)
                leaf.rotation_euler[1]=(-.4 if k==0 else .4)
    # Coral branches made from tapered cones
    for idx,(x,y,z,ma) in enumerate([(-7,.2,-1.25,coral1),(-4,.5,-1.35,coral2),(5,.3,-1.3,coral3),(8,.4,-1.3,coral1)]):
        uv("Coral base",(x,y,z-.25),(.7,.48,.25),ma)
        for j in range(5):
            xx=x+(j-2)*.22
            h=1.0+.35*(j%3)
            branch=curve_obj("Branching coral",[(x,y,z-.1),(xx,y,z+.25),(xx+(j-2)*.12,y,z+h)],.10,ma)
            uv("Coral tip",(xx+(j-2)*.12,y,z+h),(.11,.11,.13),ma)
    # Rounded rocks
    rock=mat("Sea stones",(.12,.23,.29))
    for i,(x,y,s) in enumerate([(-9,.8,.55),(-5,.5,.35),(2,.8,.45),(7,.7,.5)]):
        uv("Smooth ocean stone",(x,y,-1.85),(s,s*.75,s*.45),rock)
    # Hero fish assembled under an animated root
    root=bpy.data.objects.new("Animated hero fish root",None);bpy.context.collection.objects.link(root)
    body=uv("Fish body",(0,0,0),(1.28,.62,.72),orange)
    parent_to(body,root)
    belly=uv("Cream belly",(.12,-.025,-.37),(1.0,.55,.34),cream);parent_to(belly,root)
    # tail fin as two rounded lobes
    tail1=uv("Upper tail lobe",(1.35,0,.43),(.62,.16,.48),gold);tail1.rotation_euler[1]=-.5;parent_to(tail1,root)
    tail2=uv("Lower tail lobe",(1.35,0,-.43),(.62,.16,.48),gold);tail2.rotation_euler[1]=.5;parent_to(tail2,root)
    dorsal=uv("Dorsal fin",(.05,0,.67),(.72,.12,.28),gold);dorsal.rotation_euler[1]=-.12;parent_to(dorsal,root)
    pectoral=uv("Side fin",(.25,-.48,-.05),(.48,.09,.28),gold);pectoral.rotation_euler[1]=.3;parent_to(pectoral,root)
    # stripes on visible side
    for i,x in enumerate([-.45,.0,.45]):
        mark=uv("Curved fish marking",(x,-.585,.08),(.075,.045,.48),stripe)
        mark.rotation_euler[1]=-.18;parent_to(mark,root)
    eye=uv("Large expressive eye",(-.78,-.52,.25),(.25,.16,.27),white);parent_to(eye,root)
    pupil=uv("Eye pupil",(-.86,-.66,.25),(.105,.07,.13),black);parent_to(pupil,root)
    glint=uv("Eye catchlight",(-.9,-.72,.32),(.045,.025,.05),white);parent_to(glint,root)
    # smiling mouth curve on front
    mouth=curve_obj("Friendly smile",[(-1.02,-.48,-.12),(-.91,-.57,-.2),(-.76,-.55,-.21)],.025,stripe);parent_to(mouth,root)
    # animated schooling of small fish in background
    smallmat=mat("Little fish teal",(.05,.65,.78))
    for i in range(4):
        r=bpy.data.objects.new("Little fish root %d"%i,None);bpy.context.collection.objects.link(r)
        b=uv("Little fish body",(0,0,0),(.34,.17,.2),smallmat);parent_to(b,r)
        t=uv("Little fish tail",(.38,0,0),(.18,.07,.15),aqua);parent_to(t,r)
        e=uv("Little fish eye",(-.16,-.14,.06),(.055,.035,.06),white);parent_to(e,r)
        y=.4+i*.42;z=.8+(i%2)*.5
        for fr,x in [(1,5.8),(120,3.4),(240,5.8)]:
            key(r,fr,(x,y,z))
    # bubbles rising
    for i in range(18):
        x=-4.5+(i%6)*1.65;y=-.5-(i%3)*.25;z=-1.1+(i//6)*.25
        b=uv("Floating bubble %02d"%i,(x,y,z),(.07+(i%3)*.025,)*3,aqua,20,12)
        for fr,dz in [(1,0),(120,1.4),(240,2.8)]:
            key(b,fr,(x,y,z+dz))
    # Natural swimming cycle: the fish faces left and swims forward.
    # Its tail beats continuously while the body gently rolls and bobs.
    for fr,loc,rot in [
        (1,(5.0,-.1,.05),(0,0,0)),
        (48,(3.1,-.1,.28),(0,.055,.025)),
        (96,(1.0,-.1,.10),(0,-.045,-.02)),
        (144,(-1.2,-.1,.26),(0,.05,.02)),
        (192,(-3.2,-.1,.08),(0,-.05,-.02)),
        (240,(-5.0,-.1,.18),(0,0,0))
    ]:
        key(root,fr,loc,rot)

    # Tail beats from side to side, with a slight alternating sweep.
    for fr in range(1,241,6):
        phase = (fr-1) * (2.0*math.pi/24.0)
        wag = math.sin(phase) * 0.42
        tail1.rotation_euler=(0,-.5,wag)
        tail1.keyframe_insert(data_path="rotation_euler",frame=fr)
        tail2.rotation_euler=(0,.5,wag)
        tail2.keyframe_insert(data_path="rotation_euler",frame=fr)

        # Pectoral fin paddles to propel the fish.
        flap = math.sin(phase + math.pi/2) * 0.22
        pectoral.rotation_euler=(flap,.3,0)
        pectoral.keyframe_insert(data_path="rotation_euler",frame=fr)

    # Tiny body undulation makes the swimming feel alive rather than sliding.
    for fr in range(1,241,12):
        phase = (fr-1) * (2.0*math.pi/48.0)
        root.rotation_euler=(0,math.sin(phase)*.045,math.sin(phase)*.018)
        root.keyframe_insert(data_path="rotation_euler",frame=fr)
        root.location.z=.16 + math.sin(phase*2)*.11
        root.keyframe_insert(data_path="location",index=2,frame=fr)
    # Camera and cinematic framing
    bpy.ops.object.camera_add(location=(0,-17,4.0));cam=bpy.context.object
    cam.name="Cinematic tracking camera";look(cam,(0,0,-.1));cam.data.lens=48
    bpy.context.scene.camera=cam
    # focus plane for subtle depth of field
    cam.data.dof.use_dof=True;cam.data.dof.focus_object=body;cam.data.dof.aperture_fstop=8
    # Soft key and rim lighting
    bpy.ops.object.light_add(type="AREA",location=(-4,-7,8))
    keylight=bpy.context.object;keylight.data.energy=1800;keylight.data.shape="DISK";keylight.data.size=8;look(keylight,(0,0,0))
    bpy.ops.object.light_add(type="AREA",location=(6,2,5))
    rim=bpy.context.object;rim.data.energy=1300;rim.data.color=(.18,.72,1.0);rim.data.size=6;look(rim,(0,0,0))
    bpy.ops.object.light_add(type="AREA",location=(0,-2,-.2))
    fill=bpy.context.object;fill.data.energy=500;fill.data.color=(1.0,.42,.18);fill.data.size=7;look(fill,(0,0,0))
    # Ambient world
    world=bpy.data.worlds.new("Ocean atmosphere") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world=world;world.use_nodes=True
    world.node_tree.nodes["Background"].inputs[0].default_value=(.015,.09,.16,1)
    world.node_tree.nodes["Background"].inputs[1].default_value=.45
    scene=bpy.context.scene
    scene.frame_start=1;scene.frame_end=240;scene.render.fps=24
    scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"taa_render_samples"):scene.eevee.taa_render_samples=32
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB"
    scene.render.filepath=os.path.abspath(os.path.join(out,"frame_"))
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.render.image_settings.color_mode="RGB"
    scene.render.filepath=os.path.abspath(os.path.join(out,"frame_"))
    scene.camera.data.lens=48
    # Motion blur for a smoother cinematic feel
    if hasattr(scene,"render") and hasattr(scene.render,"use_motion_blur"):scene.render.use_motion_blur=True
    # Blender 5.x changed the Action API; keyframe_insert already uses
    # Bezier interpolation by default, so avoid accessing Action.fcurves.
    scene.frame_set(1)
    bpy.ops.render.render(animation=True)

if __name__=="__main__":build(args().output_dir)
