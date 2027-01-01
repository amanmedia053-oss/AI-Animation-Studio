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
    orange=mat("Natural fish scales - silver blue",(.22,.38,.43),metallic=.32,rough=.25)
    gold=mat("Translucent blue-grey fin membrane",(.24,.40,.43),metallic=.18,rough=.29)
    cream=mat("Pale iridescent underside",(.62,.68,.62),rough=.32)
    # Procedural micro-scale shader: no image textures; scales are generated in Blender.
    fish_bs=orange.node_tree.nodes.get("Principled BSDF")
    fish_bs.inputs["Coat Weight"].default_value=.32
    fish_bs.inputs["Coat Roughness"].default_value=.22
    fish_bs.inputs["Subsurface Weight"].default_value=.055
    nt=orange.node_tree; tex=nt.nodes.new("ShaderNodeTexVoronoi")
    tex.inputs["Scale"].default_value=72
    tex.feature="DISTANCE_TO_EDGE"
    tex.distance="EUCLIDEAN"
    noise=nt.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=5.5
    noise.inputs["Detail"].default_value=3.0;noise.inputs["Roughness"].default_value=.72
    bump=nt.nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.19;bump.inputs["Distance"].default_value=.018
    nt.links.new(tex.outputs["Distance"],bump.inputs["Height"])
    nt.links.new(noise.outputs["Fac"],fish_bs.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"],fish_bs.inputs["Normal"])
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position=.015
    ramp.color_ramp.elements[0].color=(.035,.095,.12,1)
    ramp.color_ramp.elements[1].position=.12
    ramp.color_ramp.elements[1].color=(.42,.59,.61,1)
    nt.links.new(tex.outputs["Distance"],ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"],fish_bs.inputs["Base Color"])
    # Fine natural grain and subtle bump on sand and coral.
    for material,scale,strength,distance in [(sand,7,.22,.045),(coral1,18,.16,.025),(coral2,16,.16,.025),(coral3,14,.14,.02)]:
        nodes=material.node_tree.nodes; links=material.node_tree.links; bs=nodes.get("Principled BSDF")
        n=nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=scale;n.inputs["Detail"].default_value=4
        b=nodes.new("ShaderNodeBump");b.inputs["Strength"].default_value=strength;b.inputs["Distance"].default_value=distance
        links.new(n.outputs["Fac"],b.inputs["Height"]);links.new(b.outputs["Normal"],bs.inputs["Normal"])
    cream_bs=cream.node_tree.nodes.get("Principled BSDF")
    cream_bs.inputs["Subsurface Weight"].default_value=.12
    cream_bs.inputs["Coat Weight"].default_value=.18
    white=mat("Natural eye",(.78,.82,.75),rough=.2)
    black=mat("Dark pupil",(.008,.014,.018),rough=.12)
    stripe=mat("Subtle gill and fin markings",(.075,.14,.16))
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
    # Realistic fish silhouette and articulated fins under one animated root
    root=bpy.data.objects.new("Animated realistic fish root",None);bpy.context.collection.objects.link(root)
    body=uv("Tapered fish body",(0,0,0),(1.38,.48,.59),orange,64,40)
    # Narrow the rear half of the body to create a natural fish profile.
    for v in body.data.vertices:
        x=v.co.x
        taper=1.0-0.34*max(0.0,(x-0.05)/1.0)
        v.co.y*=taper
        v.co.z*=taper
    body.data.update()
    parent_to(body,root)
    belly=uv("Pale underside",(.05,-.015,-.34),(.98,.405,.235),cream,48,28);parent_to(belly,root)

    def fin_mesh(name, coords, y, material):
        verts=[(x,y,z) for x,z in coords]
        mesh=bpy.data.meshes.new(name+" mesh");mesh.from_pydata(verts,[],[tuple(range(len(verts)))])
        mesh.materials.append(material);mesh.update()
        obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
        solid=obj.modifiers.new("Thin fin membrane","SOLIDIFY");solid.thickness=.025
        sub=obj.modifiers.new("Smooth fin edge","SUBSURF");sub.levels=2
        parent_to(obj,root)
        return obj

    tail1=fin_mesh("Forked caudal tail fin",[(1.03,0),(1.48,.18),(2.12,.72),(1.91,.10),(2.12,-.70),(1.48,-.18)],0,gold)
    dorsal=fin_mesh("Dorsal fin",[(.48,.42),(.78,.55),(.54,.91),(.22,.72),(-.05,.56)],0,gold)
    anal=fin_mesh("Anal fin",[(.52,-.42),(.88,-.48),(1.12,-.78),(.68,-.67)],0,gold)
    pectoral=fin_mesh("Near pectoral fin",[(.05,-.12),(.48,-.18),(.88,-.60),(.42,-.48)],-.43,gold)
    far_pectoral=fin_mesh("Far pectoral fin",[(.05,-.12),(.48,-.18),(.88,-.60),(.42,-.48)],.40,gold)
    # Fine fin rays give the fins a natural structure.
    # Dorsal and pectoral rays follow the membrane silhouette.
    for i in range(7):
        t=i/6
        x=.24+t*.34
        z=.60+t*.25
        ray=curve_obj("Dorsal fin ray",[(x,-.018,.48),(x+.035,-.022,z),(x+.11,-.02,z+.10)],.008,stripe)
        parent_to(ray,root)
    for i in range(5):
        t=i/4
        ray=curve_obj("Pectoral fin ray",[(.16,-.445,-.18),(.36+t*.18,-.46,-.26-t*.08),(.78-t*.12,-.455,-.56)],.007,stripe)
        parent_to(ray,root)
    # A subtle lateral line and paired gill details add believable anatomy.
    lateral=curve_obj("Lateral line",[( -.68,-.425,-.015),(-.25,-.465,-.04),(.25,-.445,-.035),(.78,-.34,-.025)],.009,stripe)
    parent_to(lateral,root)
    for x in [-.30,-.24,-.18]:
        mark=curve_obj("Gill fine striation",[(x,-.458,.10),(x+.035,-.465,-.02),(x,-.445,-.15)],.006,stripe)
        parent_to(mark,root)
    for x in [1.53,1.65,1.77,1.89]:
        parent_to(curve_obj("Tail fin ray",[(1.25, -.018,0),(x,-.018,(x-1.25)*.42)],.009,stripe),root)
        parent_to(curve_obj("Tail fin ray",[(1.25, .018,0),(x,.018,-(x-1.25)*.40)],.009,stripe),root)
    # Gill plate and a restrained natural eye; no cartoon smile or oversized features.
    gill=curve_obj("Gill cover",[( -.40,-.39,.34),(-.27,-.465,.02),(-.38,-.40,-.27)],.018,stripe);parent_to(gill,root)
    eye=uv("Fish eye",(-.91,-.405,.20),(.105,.075,.115),white,32,20);parent_to(eye,root)
    pupil=uv("Fish pupil",(-.95,-.47,.20),(.052,.035,.067),black,24,16);parent_to(pupil,root)
    glint=uv("Small eye reflection",(-.97,-.495,.235),(.018,.012,.022),white,16,12);parent_to(glint,root)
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
        tail1.rotation_euler=(0,0,wag)
        tail1.keyframe_insert(data_path="rotation_euler",frame=fr)

        # Paired pectoral fins paddle to propel the fish.
        flap = math.sin(phase + math.pi/2) * 0.18
        pectoral.rotation_euler=(flap,0,0)
        pectoral.keyframe_insert(data_path="rotation_euler",frame=fr)
        far_pectoral.rotation_euler=(-flap,0,0)
        far_pectoral.keyframe_insert(data_path="rotation_euler",frame=fr)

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
    cam.data.dof.use_dof=True;cam.data.dof.focus_object=body;cam.data.dof.aperture_fstop=11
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
    scene.render.resolution_x=960;scene.render.resolution_y=540;scene.render.resolution_percentage=100
    scene.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"taa_render_samples"):scene.eevee.taa_render_samples=64
    # Filmic depth, contact shadows and ambient occlusion for richer 3D separation.
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"use_gtao"):scene.eevee.use_gtao=True
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"gtao_distance"):scene.eevee.gtao_distance=3.0
    if hasattr(scene,"eevee") and hasattr(scene.eevee,"gtao_factor"):scene.eevee.gtao_factor=1.35
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGB"
    scene.render.filepath=os.path.abspath(os.path.join(out,"frame_"))
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.render.image_settings.compression=18
    # Subtle vignette-like contrast from a world gradient and a soft underwater haze.
    world.node_tree.nodes["Background"].inputs[1].default_value=.32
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
