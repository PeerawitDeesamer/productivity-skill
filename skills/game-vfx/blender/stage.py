"""Shared stage for moving previews: ground, dusk light, camera, picture cards, keyframes, video. See preview_inferno.py."""
import bpy, math, os
import numpy as np
from mathutils import Vector as V, Quaternion
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def out(x): return 1 - (1 - min(1, max(0, x))) ** 3
class Stage:
    def __init__(s, art, blend, seconds, fps=24, cam=(0, -7.6, 2.9), look=(0, 0, 1.25), lens=34, ground=(.035, .05, .045)):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(art, blend)); s.art, s.sc, s.fps, s.n, s.mats = art, bpy.context.scene, fps, int(seconds * fps), {}
        for o in list(s.sc.objects):
            if o.type in ("CAMERA", "LIGHT"): bpy.data.objects.remove(o)
            else: o.hide_render = True
        s.sc.render.fps = fps; s.sc.frame_start, s.sc.frame_end = 1, s.n; c = s.cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.sc.collection.objects.link(c); s.sc.camera = c; c.data.lens = lens; c.location = s.eye = V(cam); s.face = (V(look) - s.eye).to_track_quat("-Z", "Y"); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = s.face
        bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; m = bpy.data.materials.new("ground"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*ground, 1); b.inputs["Roughness"].default_value = .9; g.data.materials.append(m)
        w = bpy.data.worlds.new("w"); s.sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.055, .06, .13, 1); s.lamp("SUN", (0, 0, 5), 1.7, (.85, .9, 1), angle=.2).rotation_euler = (.7, .3, .4)
        s.quad = bpy.data.meshes.new("card"); s.quad.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); u = s.quad.uv_layers.new(); [setattr(u.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    def lamp(s, kind, loc, e, c, **k): l = bpy.data.lights.new("l", kind); l.energy = e; l.color = c; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new("l", l); o.location = loc; s.sc.collection.objects.link(o); return o
    def copy(s, name): o = bpy.data.objects[name].copy(); o.hide_render = False; s.sc.collection.objects.link(o); return o
    def _mat(s, pic, add):
        m = bpy.data.materials.new(pic); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); n = T.nodes.new; L = T.links.new; tex = n("ShaderNodeTexImage"); tex.image = bpy.data.images.load(next(p for p in (os.path.join(d, f"vfx_soft_{pic}.png") for d in (s.art, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../art"))) if os.path.exists(p)), check_existing=True); tex.image.colorspace_settings.name = "Non-Color"; tex.extension = "CLIP"
        info = n("ShaderNodeObjectInfo"); mul = n("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(tex.outputs["Alpha"], mul.inputs[0]); L(info.outputs["Alpha"], mul.inputs[1]); o = n("ShaderNodeOutputMaterial"); t = n("ShaderNodeBsdfTransparent"); m.surface_render_method = "BLENDED"
        if pic in ("smoke", "flame"):                             # flipbook: custom property "frame" 0..15 picks the cell
            uv, at, x, y, dx, fl, dy, c, q = n("ShaderNodeUVMap"), n("ShaderNodeAttribute"), n("ShaderNodeMath"), n("ShaderNodeMath"), n("ShaderNodeMath"), n("ShaderNodeMath"), n("ShaderNodeMath"), n("ShaderNodeCombineXYZ"), n("ShaderNodeVectorMath"); at.attribute_type = "OBJECT"; at.attribute_name = "frame"
            x.operation = "MODULO"; x.inputs[1].default_value = 4; L(at.outputs["Fac"], x.inputs[0]); dx.operation = "DIVIDE"; dx.inputs[1].default_value = 4; L(x.outputs[0], dx.inputs[0]); y.operation = "DIVIDE"; y.inputs[1].default_value = 4; L(at.outputs["Fac"], y.inputs[0]); fl.operation = "FLOOR"; L(y.outputs[0], fl.inputs[0]); dy.operation = "MULTIPLY_ADD"; dy.inputs[1].default_value = -.25; dy.inputs[2].default_value = .75; L(fl.outputs[0], dy.inputs[0]); L(dx.outputs[0], c.inputs[0]); L(dy.outputs[0], c.inputs[1])
            q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = (.25, .25, 0); L(uv.outputs[0], q.inputs[0]); L(c.outputs[0], q.inputs[2]); L(q.outputs[0], tex.inputs[0])
        e = n("ShaderNodeEmission"); mx = n("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L(info.outputs["Color"], mx.inputs[6]); L(tex.outputs["Color"], mx.inputs[7]); L(mx.outputs[2], e.inputs[0])
        if add: L(mul.outputs[0], e.inputs[1]); a = n("ShaderNodeAddShader"); L(e.outputs[0], a.inputs[0]); L(t.outputs[0], a.inputs[1])
        else: a = n("ShaderNodeMixShader"); L(mul.outputs[0], a.inputs[0]); L(t.outputs[0], a.inputs[1]); L(e.outputs[0], a.inputs[2])
        L(a.outputs[0], o.inputs[0]); return m
    def card(s, pic, rgb, add=True):
        k = (pic, add); s.mats[k] = s.mats.get(k) or s._mat(pic, add); o = bpy.data.objects.new(pic, s.quad.copy()); o.data.materials.append(s.mats[k]); o.color = (*rgb, 0); o.visible_shadow = False; o["frame"] = 0.; s.sc.collection.objects.link(o); return o
    def key(s, o, f, loc=None, rot=None, scale=None, a=None, cell=None):
        if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
        if rot is not None: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot; o.keyframe_insert("rotation_quaternion", frame=f)
        if scale is not None: o.scale = scale if hasattr(scale, "__len__") else (max(.0005, scale),) * 3; o.keyframe_insert("scale", frame=f)
        if a is not None: o.color[3] = a; o.keyframe_insert("color", index=3, frame=f)
        if cell is not None: o["frame"] = float(min(15, max(0, int(cell)))); o.keyframe_insert('["frame"]', frame=f)
    def film(s, path, width=1280, samples=24):
        sc = s.sc; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = width, width * 9 // 16; im = sc.render.image_settings; im.media_type = "VIDEO"; im.file_format = "FFMPEG"; ff = sc.render.ffmpeg; ff.format = "MPEG4"; ff.codec = "H264"; ff.constant_rate_factor = "HIGH"; sc.render.filepath = path; sc.render.use_file_extension = False; bpy.ops.render.render(animation=True); print("CHECK video", os.path.getsize(path))
    # ---------- showcase look: black world, bloom, player-sized dummy, mesh flipbooks
    def dark(s, bloom=.55, ground=(.0014, .0012, .0016), key=(1, .86, .66), rim=(.35, .55, 1), threshold=.8, size=.45):
        """near-black world so colour carries the picture; bloom stands in for Lighting's BloomEffect"""
        sc = s.sc; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.0012, .0012, .0022, 1)
        for o in list(sc.objects):
            if o.type == "LIGHT": bpy.data.objects.remove(o)
        s.lamp("SUN", (0, 0, 5), 2.2, key, angle=.3).rotation_euler = (.95, -.35, 0); s.lamp("SUN", (0, 0, 5), 1.6, rim, angle=.3).rotation_euler = (-1.0, .7, 0); bpy.data.materials["ground"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*ground, 1); bpy.data.materials["ground"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .08
        g = bpy.data.node_groups.new("comp", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); r, b, o = g.nodes.new("CompositorNodeRLayers"), g.nodes.new("CompositorNodeGlare"), g.nodes.new("NodeGroupOutput")
        for k, v in (("Type", "Bloom"), ("Threshold", threshold), ("Strength", bloom), ("Size", size)): b.inputs[k].default_value = v
        g.links.new(r.outputs["Image"], b.inputs["Image"]); g.links.new(b.outputs["Image"], o.inputs[0]); sc.compositing_node_group = g
    def dummy(s, loc=(0, 0, 0), scale=1., arms=(-.5, .5), colour=(.62, .62, .68)):
        """blocky white player: shows scale and never competes with the effect. arms = how far each arm is lifted, radians"""
        root = bpy.data.objects.new("dummy", None); s.sc.collection.objects.link(root); m = bpy.data.materials.new("dummy"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*colour, 1); b.inputs["Roughness"].default_value = .8
        for (x, y, z), d, t in (((0, 0, 1.0), (.62, .32, .64), 0), ((0, 0, 1.50), (.36, .34, .32), 0), ((-.16, .06, .34), (.29, .31, .66), .10), ((.16, -.06, .34), (.29, .31, .66), -.10), ((-.47 - .2 * abs(math.sin(arms[0])), 0, 1.0 + .3 * abs(math.sin(arms[0]))), (.28, .30, .64), arms[0]), ((.47 + .2 * abs(math.sin(arms[1])), 0, 1.0 + .3 * abs(math.sin(arms[1]))), (.28, .30, .64), arms[1])):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = d; o.rotation_euler.y = -t if z > .9 else 0; o.rotation_euler.x = 0 if z > .9 else t * 3; bpy.ops.object.transform_apply(location=False, rotation=False); k = o.modifiers.new("b", "BEVEL"); k.width = .035; k.segments = 3; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = root
        root.location = loc; root.scale = (scale,) * 3; return root
    def book(s, names, parent=None): L = [s.copy(n) for n in names]; [setattr(o, "parent", parent) for o in L if parent]; [setattr(o, "location", (0, 0, 0)) for o in L if parent]; return L
    def turn(s, book, f, i):
        """show only mesh i of a flipbook on frame f; i = None hides all"""
        for k, o in enumerate(book or []): hide = i is None or k != int(i) % len(book); (o.hide_render == hide and f > 1) or (setattr(o, "hide_render", hide), o.keyframe_insert("hide_render", frame=f))
    def still(s, path, f, width=1280, samples=32): sc = s.sc; sc.frame_set(f); sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = samples; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = width, width * 9 // 16; sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    def sheet(s, path, times, cols=4, width=450):
        """one picture with the moments in `times` (seconds): look at this, not at single frames"""
        h = width * 9 // 16; rows = math.ceil(len(times) / cols); S = np.zeros((rows * h, cols * width, 4), np.float32); S[..., 3] = 1; q = path + "_t.png"
        for i, t in enumerate(times): s.still(q, int(t * s.fps) + 1, width, 12); im = bpy.data.images.load(q, check_existing=False); a = np.empty(width * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); r = rows - 1 - i // cols; S[r * h:(r + 1) * h, i % cols * width:(i % cols + 1) * width] = a.reshape(h, width, 4)
        im = bpy.data.images.new("sheet", cols * width, rows * h); im.pixels.foreach_set(S.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); os.remove(q); print("SHEET", path)
