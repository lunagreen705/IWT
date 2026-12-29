default iwt_directed_route = ()
default iwt_directed_resume_target = None
default iwt_directed_last_checkpoint = None
# IWT B21 temporary-project adapter. Copied by build_rehearsal.py only; not part of production game/.
default iwt_directed_page = None
default iwt_directed_scene = None
default iwt_directed_host = "nora"
default iwt_directed_line_color = "#ffffff"
default iwt_directed_fired = ()
default iwt_directed_comp = ""
default iwt_directed_opacity = 1.0
default iwt_directed_camera = (640.0, 360.0, 1.0)
default iwt_directed_last_transition = None
default iwt_directed_glass = None
default iwt_directed_effect = {"mode": "off", "intensity": 0.0}
default iwt_directed_motions = {}
default iwt_directed_actor_lights = {}
default iwt_directed_scene_light = None
default iwt_directed_loops = {}
default iwt_directed_restored = False
default iwt_directed_log = ()
default persistent.iwt_directed_reduced = False
default persistent.iwt_directed_performance = False

transform iwt_directed_move(x, y, z, tx, ty, tz, duration):
    xpos 0.5
    ypos 0.5
    xanchor x
    yanchor y
    zoom z
    ease duration xanchor tx yanchor ty zoom tz

transform iwt_directed_shake(amp, seconds):
    xoffset 0
    yoffset 0
    linear (seconds/8.) xoffset amp yoffset (amp*.2)
    linear (seconds/8.) xoffset (-amp*.8) yoffset (-amp*.2)
    linear (seconds/8.) xoffset (amp*.7) yoffset (amp*.15)
    linear (seconds/8.) xoffset (-amp*.55) yoffset (-amp*.15)
    linear (seconds/8.) xoffset (amp*.4) yoffset (amp*.1)
    linear (seconds/8.) xoffset (-amp*.25) yoffset (-amp*.1)
    linear (seconds/8.) xoffset (amp*.15) yoffset 0
    linear (seconds/8.) xoffset 0 yoffset 0

transform iwt_directed_actor_tween(ax, ay, ox, oy, oz, oa, tx, ty, tz, ta, seconds):
    xanchor ax
    yanchor ay
    xpos ox
    ypos oy
    zoom oz
    alpha oa
    ease seconds xpos tx ypos ty zoom tz alpha ta

transform iwt_directed_actor_breathe(ax, ay, ox, oy, oz, oa, tx, ty, tz, ta, seconds):
    xanchor ax
    yanchor ay
    xpos ox
    ypos oy
    zoom oz
    alpha oa
    ease seconds xpos tx ypos ty zoom tz alpha ta
    block:
        ease 2.0 zoom (tz*1.012)
        ease 2.0 zoom tz
        repeat

init python:
    import math as iwt_fx_math

    def iwt_directed_low_motion():
        return persistent.iwt_directed_reduced or persistent.iwt_directed_performance

    def iwt_directed_effective_blur():
        # Only the display is degraded. The author light state and cues stay intact.
        return 0 if persistent.iwt_directed_performance else (iwt_directed_scene_light or {}).get("blur",0)

    def iwt_directed_refresh_quality():
        if iwt_directed_page is not None:
            iwt_directed_draw()
            iwt_directed_draw_fx()
            iwt_directed_draw_glass()

    def iwt_fx_rand(n):
        x = (n+0x9e3779b9) & 0xffffffff
        x = ((x ^ (x >> 16))*0x7feb352d) & 0xffffffff
        x = ((x ^ (x >> 15))*0x846ca68b) & 0xffffffff
        return (x ^ (x >> 16))/4294967296.

    def iwt_fx_seeds(count):
        return tuple((iwt_fx_rand(i*11+3)*1280, iwt_fx_rand(i*11+5)*720, iwt_fx_rand(i*11+7)) for i in range(count))

    def iwt_fx_primitives(mode, particles, t, traces=()):
        # Geometry is identical to the original effect. No rendered surfaces or
        # engine objects are cached: only small numeric tuples.
        if mode in ("paper_dust","window_light","trace_echo","nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward"):
            return iwt_fx_narrative(mode,particles,t,traces)
        ops = []
        for i, (x0, y0, v) in enumerate(particles):
            if mode == "rain":
                x, y = (x0+t*(24+v*28))%1280, (y0+t*(175+v*120))%720
                ops.append(("line","#a7b9c3",(int(x),int(y)),(int(x-6-v*8),int(y+12+v*16)),1))
            elif mode == "snow":
                x, y = (x0+iwt_fx_math.sin(t*.8+v*6)*18)%1280, (y0+t*(22+v*26))%720
                ops.append(("circle","#dfe4e2",(int(x),int(y)),max(1,int(1+v*2))))
            elif mode == "grain":
                tick=int(t*8);x=iwt_fx_rand(i*19+tick*953+17)*1280;y=iwt_fx_rand(i*19+tick*953+31)*720
                ops.append(("rect","#d8d5c8" if i%2 else "#6c6960",(int(x),int(y),max(1,int(1+v*2)),max(1,int(1+v*2)))))
            elif mode == "anomaly":
                tick=int(t*2);x=iwt_fx_rand(i*31+tick*71+9)*1280*.6;y=iwt_fx_rand(i*31+tick*71+15)*720
                ops.append(("rect","#9cb4ad",(int(x),int(y),int(60+v*280),max(1,int(1+v*3)))))
        return tuple(ops)

    def iwt_fx_narrative(mode,particles,t,traces=()):
        # B60: identical integer geometry and palette to visual-core.js.
        ops=[]
        phase=int(t*4)%16
        shift=min(phase,16-phase)
        def line(color,x,y,x2,y2,width=1):
            ops.append(("line",color,(x,y),(x2,y2),width))
        def dot(color,x,y,radius=1):
            ops.append(("circle",color,(x,y),radius))
        def box(color,x,y,n):
            line(color,x,y,x+n,y)
            line(color,x+n,y,x+n,y+n)
            line(color,x+n,y+n,x,y+n)
            line(color,x,y+n,x,y)
        def poly(color,points,width=1):
            for a,b in zip(points,points[1:]):
                line(color,a[0],a[1],b[0],b[1],width)
        if mode=="paper_dust":
            tick=int(t*12)/12.
            for x0,y0,v in particles:
                x=int(110+((x0/1280*1060+tick*(3+v*5))%1060))
                y=int(74+((y0/720*380-tick*(1+v*2))%380))
                dot("#cfbfa3",x,y,int(1+v*2))
        elif mode=="window_light":
            for i in range(4):
                line("#d7dfdf",1140+i*22+shift,76+i*13,930+i*24+shift,400+i*10,1+int(i==1))
        elif mode=="nora_observe":
            c,d="#e6e4db",shift//2
            poly(c,[(80+d,166),(80+d,136),(110+d,136)])
            poly(c,[(1200-d,166),(1200-d,136),(1170-d,136)])
            poly(c,[(80+d,366),(80+d,396),(110+d,396)])
            poly(c,[(1200-d,366),(1200-d,396),(1170-d,396)])
        elif mode=="nora_reciprocal":
            c,d="#e6e4db",shift
            poly(c,[(80,232),(132+d,232),(150+d,216)])
            poly(c,[(212,276),(160-d,276),(142-d,292)])
            poly(c,[(1068,232),(1120+d,232),(1138+d,216)])
            poly(c,[(1200,276),(1148-d,276),(1130-d,292)])
        elif mode=="aurelia_outward":
            c,d="#ff943e",shift
            poly(c,[(1100,268),(1144+d,244),(1186+d,204)],2)
            poly(c,[(1100,272),(1144+d,282),(1186+d,318)],2)
            dot(c,1098,270,2)
        elif mode=="aurelia_inward":
            c,d="#c387ff",shift//2
            box(c,1114+d,252+d,68-2*d)
            box(c,1128+d,266+d,40-2*d)
            dot(c,1148,286,2)
        elif mode=="trace_echo":
            active=set(traces)
            if "vera" in active:
                line("#50da98",80,128+shift,218,128+shift,2)
                line("#50da98",80,137+shift,166,137+shift)
            if "mila" in active:
                box("#f04454",80+shift,228,24)
                box("#f04454",86+shift,234,12)
                dot("#f04454",92+shift,240,2)
            if "laurent" in active:
                poly("#80bbff",[(1100,136+shift),(1111,111+shift),(1134,98+shift),(1160,101+shift),(1180,118+shift)],2)
                dot("#80bbff",1138,123+shift,2)
            if "gideon" in active:
                poly("#ffe362",[(80,406+shift),(112,406+shift),(126,387+shift),(124,406+shift),(155,406+shift),(166,396+shift),(164,406+shift),(205,406+shift)],2)
            if "aurelia" in active:
                line("#c387ff",1112,290+shift,1184,290+shift,2)
                line("#ff943e",1148,254+shift,1148,326+shift,2)
                box("#c387ff",1138,280+shift,20)
                dot("#ff943e",1148,290+shift,2)
        return tuple(ops)

    def iwt_fx_count(mode,strength,traces=()):
        if strength<=0: return 0
        if mode in ("window_light","nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward"):return 1
        if mode=="trace_echo":return int(any(a in traces for a in ("vera","mila","laurent","gideon","aurelia")))
        return int({"rain":90,"snow":55,"grain":220,"anomaly":6,"paper_dust":32}.get(mode,0)*strength+.5)

    def iwt_fx_alpha(mode,strength):
        return {"rain":.08+.14*strength,"snow":.12+.16*strength,"grain":.07+.10*strength,"anomaly":.06+.13*strength,
                "paper_dust":.06+.12*strength,"window_light":.035+.085*strength,"trace_echo":.08+.14*strength, **{m:.04+.08*strength for m in ("nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward")}}.get(mode,0.)

    def iwt_fx_tick(mode,t,reduced):
        if reduced:
            return ("static",0)
        frequency={"grain":8,"anomaly":2,"paper_dust":12,"window_light":4,"trace_echo":4,"nora_observe":4,"nora_reciprocal":4,"aurelia_outward":4,"aurelia_inward":4}.get(mode)
        return (mode,int(t*frequency)) if frequency else None

    def iwt_fx_delay(mode,t,reduced,count):
        if reduced or not count:
            return None
        frequency={"grain":8,"anomaly":2,"paper_dust":12,"window_light":4,"trace_echo":4,"nora_observe":4,"nora_reciprocal":4,"aurelia_outward":4,"aurelia_inward":4}.get(mode)
        return max(.001,(int(t*frequency)+1)/float(frequency)-t) if frequency else 1./24

    class IwtDirectedFx(renpy.Displayable):
        def __init__(self, mode, intensity, traces=(), **kwargs):
            super().__init__(**kwargs)
            self.mode, self.intensity = mode, intensity
            self.traces=tuple(traces)
            strength = min(1., max(0., intensity))
            self.particles = iwt_fx_seeds(iwt_fx_count(mode,strength,self.traces))
            self.last_tick = None
            self.last_ops = ()

        def render(self, width, height, st, at):
            rv = renpy.Render(1280, 720)
            c = rv.canvas()
            reduced = iwt_directed_low_motion()
            t = 0.0 if reduced else st
            tick = iwt_fx_tick(self.mode,t,reduced)
            if tick is None or tick != self.last_tick:
                self.last_ops = iwt_fx_primitives(self.mode,self.particles,t,self.traces) if self.particles else ()
                self.last_tick = tick
            for kind,*args in self.last_ops:
                getattr(c,kind)(*args)
            delay=iwt_fx_delay(self.mode,t,reduced,len(self.particles))
            if delay is not None:
                renpy.redraw(self,delay)
            return rv

    def iwt_directed_draw_fx():
        mode, intensity = iwt_directed_effect["mode"], iwt_directed_effect["intensity"]
        traces=tuple(iwt_logic_traces) if mode=="trace_echo" else ()
        if mode == "off" or intensity == 0 or not iwt_fx_count(mode,intensity,traces):
            renpy.hide("iwt_directed_fx")
        else:
            opacity = iwt_fx_alpha(mode,intensity)
            renpy.show("iwt_directed_fx", what=Transform(IwtDirectedFx(mode,intensity,traces), alpha=opacity), zorder=10)

    iwt_directed_mixers = {"music":"music","ambience":"iwt_ambience","sfx":"sfx","detail":"iwt_detail"}
    iwt_directed_channels = {"music": "iwt_ed_music", "ambience": "iwt_ed_amb", "sfx": "iwt_ed_sfx", "detail": "iwt_ed_detail"}
    renpy.music.register_channel("iwt_ed_music", mixer="music", loop=True, stop_on_mute=False)
    renpy.music.register_channel("iwt_ed_amb", mixer="iwt_ambience", loop=True, stop_on_mute=False)
    renpy.music.register_channel("iwt_ed_sfx", mixer="sfx", loop=False, stop_on_mute=False)
    renpy.music.register_channel("iwt_ed_detail", mixer="iwt_detail", loop=False, stop_on_mute=False)

    def iwt_directed_media_path(asset):
        path = iwt_directed_media.get(asset)
        return path if path and renpy.loadable(path) else None

    def iwt_directed_draw_glass():
        data = iwt_directed_glass
        if not data or not data["show"]:
            renpy.hide("iwt_directed_glass_panel")
            return
        card = iwt_directed_media_path("window_card")
        try:
            intact = card and renpy.image_size(card)==(400,460)
        except Exception:
            intact = False
        if not intact:
            renpy.hide("iwt_directed_glass_panel")
            return
        # Original geometry and original transparent leaded-window card, same
        # 800x920 -> 400x460 arrangement as production iwt_trace_window.
        composite = LiveComposite((400,460),(0,0),Transform(IwtGlass(iwt_logic_traces),zoom=.5),(0,0),card)
        renpy.show("iwt_directed_glass_panel",what=Transform(composite,zoom=data["scale"],alpha=data["opacity"],pos=(data["x"],data["y"]),xanchor=0,yanchor=0),zorder=12)

    def iwt_directed_blink_frame(st, at, base, closed, interval, duration):
        if iwt_directed_low_motion():
            return base, None
        phase = (st*1000.) % interval
        if phase >= interval-duration:
            return closed, max(.01,(interval-phase)/1000.)
        return base, max(.01,(interval-duration-phase)/1000.)

    def iwt_directed_draw(old_camera=None, duration=0, shake=None, actor_move=None):
        # IWT background/body coordinate system is always 1280×720.
        layers = [Solid("#181d19")]
        comp = iwt_directed_compositions.get(iwt_directed_comp, {})
        bg = iwt_directed_media_path(comp.get("background"))
        scene_light = iwt_directed_scene_light or {}
        if bg:
            layers.append(Transform(bg, xysize=(1280, 720), alpha=iwt_directed_opacity, blur=iwt_directed_effective_blur()))
        for entry in comp.get("slots", []):
            asset, x, y, w, h = entry[:5]
            crop = entry[5] if len(entry) > 5 else None
            actor, fx, fy = entry[6:9] if len(entry) >= 9 else (None, x+w/2., y+h)
            blink = entry[9] if len(entry) > 9 else None
            path = iwt_directed_media_path(asset)
            if path:
                art = Transform(path, crop=crop) if crop else path
                if blink:
                    blink_path = iwt_directed_media_path(blink[0])
                    if blink_path:
                        closed = Transform(blink_path, crop=blink[1]) if blink[1] else blink_path
                        art = DynamicDisplayable(iwt_directed_blink_frame, art, closed, blink[2], blink[3])
                light = iwt_directed_actor_lights.get(actor)
                base = Transform(art, xysize=(w, h), matrixcolor=TintMatrix(iwt_directed_tint(light)) if light else None)
                motion = iwt_directed_motions.get(actor, iwt_directed_motion_default())
                ax, ay = (fx-x)/float(w), (fy-y)/float(h)
                tx, ty, tz, ta = fx+motion["dx"], fy+motion["dy"], motion["scale"], motion["opacity"]
                if actor_move and actor_move[0] == actor and actor_move[2] > 0 and not iwt_directed_low_motion():
                    old = actor_move[1];ox,oy,oz,oa = fx+old["dx"],fy+old["dy"],old["scale"],old["opacity"]
                    transform = iwt_directed_actor_breathe if motion["breath"] else iwt_directed_actor_tween
                    layers.append(At(base,transform(ax,ay,ox,oy,oz,oa,tx,ty,tz,ta,actor_move[2]/1000.)))
                elif motion["breath"] and not iwt_directed_low_motion():
                    layers.append(At(base,iwt_directed_actor_breathe(ax,ay,tx,ty,tz,ta,tx,ty,tz,ta,.001)))
                else:
                    layers.append(Transform(base,xpos=tx,ypos=ty,xanchor=ax,yanchor=ay,zoom=tz,alpha=ta))
        if scene_light.get("opacity", 0):
            layers.append(Transform(Solid(scene_light["color"]), alpha=scene_light["opacity"]))
        frame = Fixed(*layers, xysize=(1280, 720))
        x, y, zoom = iwt_directed_camera
        if old_camera and duration and not iwt_directed_low_motion():
            ox, oy, oz = old_camera
            frame = At(frame, iwt_directed_move(ox/1280., oy/720., oz, x/1280., y/720., zoom, duration/1000.))
        else:
            frame = Transform(frame, xpos=0.5, ypos=0.5, xanchor=x/1280., yanchor=y/720., zoom=zoom)
        if shake and shake[1] > 0 and not iwt_directed_low_motion():
            frame = At(frame, iwt_directed_shake(shake[0], shake[1]/1000.))
        renpy.show("iwt_directed_stage", what=frame)

    def iwt_directed_motion_default():
        return dict(dx=0,dy=0,scale=1.0,opacity=1.0,breath=False)

    def iwt_directed_tint(light):
        color=light["color"]
        return "#" + "".join("%02x" % int(255+(int(color[i:i+2],16)-255)*light["opacity"]+.5) for i in (1,3,5))

    def iwt_directed_portrait(actor):
        spec = iwt_directed_compositions.get(iwt_directed_comp, {}).get("portraits", {}).get(actor)
        if not spec:
            return None
        asset, crop = spec
        path = iwt_directed_media_path(asset)
        if not path:
            return None
        art = Transform(path, crop=crop) if crop else path
        return Transform(art, xysize=(134, 134), fit="contain", matrixcolor=SaturationMatrix(0.0))

    def iwt_directed_note(cue, disposition):
        store.iwt_directed_log = (iwt_directed_log + ((cue, disposition),))[-256:]
        renpy.log("IWT directed cue {} {}".format(cue, disposition))

    def iwt_directed_current():
        return iwt_directed_pages.get(iwt_directed_page, ())

    def iwt_directed_stop_channel(channel, fadeout=0):
        renpy.music.stop(channel=iwt_directed_channels[channel], fadeout=fadeout/1000.)

    def iwt_directed_play_loop(data, restore=False):
        channel = iwt_directed_channels[data["channel"]]
        path = iwt_directed_media_path(data["asset"])
        if path:
            same = renpy.music.get_playing(channel=channel) == path
            renpy.music.set_volume(data["volume"], delay=data.get("fadeIn",0)/1000. if same and not restore else 0, channel=channel)
            renpy.music.play(path, channel=channel, loop=True, if_changed=True, fadeout=0 if restore else data.get("fadeOut",0)/1000., fadein=0 if restore else data.get("fadeIn",0)/1000.)
        else:
            renpy.music.stop(channel=channel, fadeout=0)

    def iwt_directed_cue_allowed(cue_id):
        import operator
        comparisons={"eq":operator.eq,"ne":operator.ne,"lt":operator.lt,"lte":operator.le,"gt":operator.gt,"gte":operator.ge}
        for condition in iwt_directed_cue_conditions.get(cue_id,()):
            if condition["kind"]=="trace":
                if (condition["actor"] in iwt_logic_traces)!=condition["has"]:return False
            else:
                if condition["flag"] not in iwt_logic_flags or not comparisons[condition["op"]](iwt_logic_flags[condition["flag"]],condition["value"]):return False
        return True

    def iwt_directed_fire(cue_id, restore=False):
        # Timer callbacks can arrive after a screen transition; never apply another page's cue.
        cue = next((c for c in iwt_directed_current() if c["id"] == cue_id), None)
        if cue is None or cue_id in iwt_directed_fired:
            return
        store.iwt_directed_fired = iwt_directed_fired + (cue_id,)
        if not iwt_directed_cue_allowed(cue_id):
            iwt_directed_note(cue_id,"condition-suppressed")
            return
        kind, d = cue["type"], cue["data"]
        suppress = restore or iwt_directed_restored or renpy.in_rollback() or renpy.is_skipping()
        if kind == "composition":
            store.iwt_directed_comp, store.iwt_directed_opacity = d["composition"], d["opacity"]
            store.iwt_directed_motions, store.iwt_directed_actor_lights = {}, {}
            iwt_directed_draw()
            if not suppress and iwt_directed_comp in iwt_directed_review_cg:
                iwt_ui_mark("iwt_directed_seen_cg",iwt_directed_comp)
        elif kind == "camera":
            old = iwt_directed_camera
            store.iwt_directed_camera = (d["x"], d["y"], d["zoom"])
            iwt_directed_draw(old, 0 if suppress else d["duration"])
        elif kind == "shake":
            if not suppress and not iwt_directed_low_motion():
                iwt_directed_draw(shake=(d["amplitude"],d["duration"]))
        elif kind == "transition":
            store.iwt_directed_last_transition = "suppressed" if suppress else "reduced" if persistent.iwt_directed_reduced else "performance" if persistent.iwt_directed_performance else d.get("mode","dissolve")
            if not suppress and not iwt_directed_low_motion() and d["duration"]:
                seconds, mode = d["duration"]/1000., d.get("mode", "dissolve")
                if mode == "mask":
                    path=iwt_directed_media_path(d.get("maskAsset"))
                    try:
                        intact=path and renpy.image_size(path)==(1280,720)
                    except Exception:
                        intact=False
                    store.iwt_directed_last_transition = "mask" if intact else "dissolve-fallback"
                    transition=ImageDissolve(path,seconds,ramplen=d["ramp"],reverse=d["reverse"]) if intact else Dissolve(seconds)
                else:
                    transition = Fade(seconds/2, 0, seconds/2) if mode == "fade_black" else (CropMove(seconds, "wipeleft") if mode == "wipe_left" else Dissolve(seconds))
                renpy.transition(transition, layer="master")
        elif kind == "motion":
            actor = d["actor"]
            old = iwt_directed_motions.get(actor, iwt_directed_motion_default())
            motions = dict(iwt_directed_motions); motions[actor] = dict(d)
            store.iwt_directed_motions = motions
            iwt_directed_draw(actor_move=(actor, old, 0 if suppress else d["duration"]))
        elif kind == "lighting":
            if d["target"] == "scene":
                store.iwt_directed_scene_light = dict(d)
            else:
                lights = dict(iwt_directed_actor_lights); lights[d["actor"]] = dict(d)
                store.iwt_directed_actor_lights = lights
            iwt_directed_draw()
        elif kind == "glass":
            store.iwt_directed_glass = dict(d)
            iwt_directed_draw_glass()
        elif kind == "effect":
            store.iwt_directed_effect = dict(d)
            iwt_directed_draw_fx()
        elif kind == "dialogue":
            if d["host"] != "keep":
                store.iwt_directed_host = d["host"]
            store.iwt_directed_line_color = d.get("color") or "#ffffff"
        elif kind == "audio":
            channel = d["channel"]
            loops = dict(iwt_directed_loops)
            if d["action"] == "stop":
                loops.pop(channel, None)
                store.iwt_directed_loops = loops
                iwt_directed_stop_channel(channel, 0 if suppress else d.get("fadeOut",0))
            elif d["action"] == "volume":
                if channel in loops:
                    updated = dict(loops[channel]); updated["volume"] = d["volume"]; loops[channel] = updated
                    store.iwt_directed_loops = loops
                renpy.music.set_volume(d["volume"], delay=0 if suppress else d.get("ramp",0)/1000.,channel=iwt_directed_channels[channel])
            elif d["loop"]:
                loops[channel] = dict(d)
                store.iwt_directed_loops = loops
                iwt_directed_play_loop(d,restore=suppress)
                if not suppress and channel == "music" and d["asset"] in iwt_directed_review_music and iwt_directed_media_path(d["asset"]):
                    iwt_ui_mark("iwt_directed_seen_music",d["asset"])
            else:
                loops.pop(channel, None)
                store.iwt_directed_loops = loops
                iwt_directed_stop_channel(channel,0 if suppress else d.get("fadeOut",0))
                path = iwt_directed_media_path(d["asset"])
                if not suppress and path:
                    engine_channel = iwt_directed_channels[channel]
                    renpy.music.set_volume(d["volume"], channel=engine_channel)
                    renpy.music.play(path, channel=engine_channel, loop=False, fadeout=0, fadein=d.get("fadeIn",0)/1000.)
                    iwt_directed_note(cue_id, "one-shot")
                else:
                    iwt_directed_note(cue_id, "silent-or-suppressed")
                return
        iwt_directed_note(cue_id, "restore" if suppress else "apply")

    def iwt_directed_enter(scene, line, force_restore=False):
        # Host persists across interjections in the same scene. The author can
        # explicitly override it; a new scene begins in neutral Esther host.
        if iwt_directed_scene != scene or line == 0:
            store.iwt_directed_host = "nora"
        store.iwt_directed_scene = scene
        store.iwt_directed_line_color = "#ffffff"
        store.iwt_directed_page = (scene, line)
        store.save_name = iwt_directed_review_scenes.get(scene,scene) + " / " + str(line+1)
        store.iwt_directed_fired = ()
        store.iwt_directed_restored = bool(force_restore or renpy.in_rollback() or iwt_directed_resume_target == (scene,line))
        if iwt_directed_resume_target == (scene,line):
            store.iwt_directed_resume_target = None
        for channel in ("sfx", "detail"):
            iwt_directed_stop_channel(channel)
        for cue in iwt_directed_current():
            if cue["at"] == 0 or iwt_directed_restored:
                iwt_directed_fire(cue["id"], restore=iwt_directed_restored)
        iwt_directed_draw_glass()
        # A persistent echo reads current acquired traces on every page; it
        # never manufactures or stores an additional trace.
        if iwt_directed_effect["mode"]=="trace_echo":
            iwt_directed_draw_fx()

    def iwt_directed_leave(record=True):
        # Fast readers do not wait for delayed cues. Carry forward persistent state,
        # but suppress any not-yet-fired one-shot, transition and animated movement.
        for cue in iwt_directed_current():
            if cue["id"] not in iwt_directed_fired:
                iwt_directed_fire(cue["id"], restore=True)
        for channel in ("sfx", "detail"):
            iwt_directed_stop_channel(channel)
        if record and iwt_directed_page is not None and not renpy.in_rollback():
            iwt_ui_mark("iwt_directed_seen_lines",iwt_directed_page)
        store.iwt_directed_page = None

    def iwt_directed_replay_page(scene,line):
        # Author-reviewed semantic replays restore persistent cue targets only.
        iwt_directed_enter(scene,line,force_restore=True)
        iwt_directed_leave(record=False)

    def iwt_directed_route_edge(scene,kind,target,text=""):
        if len(iwt_directed_route)>=1001:
            return
        store.iwt_directed_route = iwt_directed_route + ({"scene":scene,"kind":kind,"target":target,"text":text,"sceneKey":iwt_directed_checkpoint_scene_keys.get(scene),"targetKey":iwt_directed_checkpoint_scene_keys.get(target)},)

    def iwt_directed_export_checkpoint():
        import os,json,time,uuid
        page=iwt_directed_checkpoint_pages.get(iwt_directed_page)
        if not page or len(iwt_directed_route)>1000 or len(page.get("text",""))>30000 or any(len(r.get("text",""))>30000 for r in iwt_directed_route):
            renpy.notify("目前不是可攜進度頁，或已超過路線上限。")
            return
        try:
            scene,index=iwt_directed_page
            data={"kind":"iwt-portable-checkpoint","schema":1,"entry":iwt_directed_checkpoint_entry,"entryKey":iwt_directed_checkpoint_scene_keys.get(iwt_directed_checkpoint_entry),"scene":scene,"sceneKey":iwt_directed_checkpoint_scene_keys.get(scene),"page":page,"route":list(iwt_directed_route),"state":{"flags":dict(iwt_logic_flags),"traces":list(iwt_logic_traces)}}
            raw=json.dumps(data,ensure_ascii=False,indent=2)
            if len(raw.encode("utf8"))>2*1024*1024:raise ValueError("進度過大")
            folder=renpy.config.savedir
            os.makedirs(folder,exist_ok=True)
            path=os.path.join(folder,"iwt-checkpoint-"+str(int(time.time()))+"-"+uuid.uuid4().hex[:8]+".json")
            with open(path,"x",encoding="utf8") as output:output.write(raw+"\n")
            store.iwt_directed_last_checkpoint=path
            renpy.notify("已匯出可攜進度："+path)
        except Exception as exc:
            renpy.notify("無法匯出進度："+str(exc))

    def iwt_directed_restore():
        store.iwt_directed_restored = True
        for channel in iwt_directed_channels:
            iwt_directed_stop_channel(channel)
        for data in iwt_directed_loops.values():
            iwt_directed_play_loop(data,restore=True)
        # Native save checkpoints are at say interactions, not exact animation frames.
        # Restore the saved page's persistent targets, never restart its one-shots.
        for cue in iwt_directed_current():
            if cue["id"] not in iwt_directed_fired:
                iwt_directed_fire(cue["id"], restore=True)
        iwt_directed_draw()
        iwt_directed_draw_fx()
        iwt_directed_draw_glass()

    def iwt_directed_reset():
        store.iwt_directed_page, store.iwt_directed_fired = None, ()
        store.iwt_directed_route, store.iwt_directed_resume_target = (), None
        store.iwt_directed_scene, store.iwt_directed_host, store.iwt_directed_line_color = None, "nora", "#ffffff"
        store.iwt_directed_comp, store.iwt_directed_opacity = "", 1.0
        store.iwt_directed_camera = (640., 360., 1.)
        store.iwt_directed_effect = {"mode":"off","intensity":0.0}
        store.iwt_directed_glass = None
        store.iwt_directed_last_transition = None
        iwt_directed_draw_glass()
        store.iwt_directed_motions, store.iwt_directed_actor_lights, store.iwt_directed_scene_light = {}, {}, None
        iwt_directed_draw_fx()
        store.iwt_directed_loops = {}
        store.iwt_directed_restored = False
        store.iwt_directed_log = ()
        for channel in iwt_directed_channels:
            iwt_directed_stop_channel(channel)
        iwt_directed_draw()

    def iwt_directed_shutdown():
        for channel in iwt_directed_channels:
            iwt_directed_stop_channel(channel)
        store.iwt_directed_loops = {}
        store.iwt_directed_page = None
        renpy.hide("iwt_directed_stage")
        renpy.hide("iwt_directed_fx")
        store.iwt_directed_glass = None
        iwt_directed_draw_glass()
        store.iwt_directed_effect = {"mode":"off","intensity":0.0}

    def iwt_directed_panel_height(what, portrait, large):
        # Conservative width estimate only sizes the panel; the native viewport
        # handles actual glyph layout and arbitrarily longer lines.
        import unicodedata
        size = 35 if large else 31
        width = 850 if portrait else 990
        capacity = max(1, int(width / (size * .58)))
        rows = sum(max(1, (sum(2 if unicodedata.east_asian_width(c) in ("W","F","A") else 1 for c in row)+capacity-1)//capacity) for row in str(what).split("\n"))
        return max(188, min(520, 100+rows*(size+11)))

    def iwt_directed_scroll_id():
        scene, line = iwt_directed_page or ("unbound",0)
        return "ed_dialogue_scroll_%s_%d" % (scene,line)

    # Static host geometry drawn in the panel margin, separate from traces
    # and from speaker/portrait. Palette uses the original IWT cast study.
    iwt_directed_host_styles = {
        "nora": ("#d7dfdf", "_"), "vera": ("#50da98", "—"),
        "mila": ("#f04454", "■"), "laurent": ("#80bbff", "◎"),
        "gideon": ("#ffe362", "▲"), "aurelia": ("#c387ff", "╫")
    }
    def iwt_directed_host_style():
        return iwt_directed_host_styles.get(iwt_directed_host, iwt_directed_host_styles["nora"])

    class IwtDirectedHostFrame(renpy.Displayable):
        def __init__(self, host, height):
            super().__init__()
            self.host, self.height = host, int(height)

        def render(self, width, height, st, at):
            import math
            w, h = 1280, self.height
            result = renpy.Render(w, h)
            pen = result.canvas()
            colour = iwt_directed_host_styles.get(self.host, iwt_directed_host_styles["nora"])[0]
            # Compact margin geometry, intentionally never crosses dialogue.
            pen.rect("#d7dfdf", (1,1,w-2,h-2),2)
            if self.host == "vera":
                pen.rect("#39b87e",(0,h-6,w,5))
            elif self.host == "mila":
                pen.rect("#8e2033",(3,3,w-6,h-6),4)
                pen.rect(colour,(10,10,w-20,h-20),2)
                for x in (10,w-10):
                    for y in (10,h-10):
                        pen.rect(colour,(x-4,y-4,8,8))
            elif self.host == "laurent":
                for x,y,sign in ((w-2,2,-1),(2,h-2,1)):
                    for radius in (18,26):
                        pts=[(x+sign*int(radius*math.cos(math.pi*j/48)),y-sign*int(radius*math.sin(math.pi*j/48))) for j in range(25)]
                        pen.lines(colour,False,pts,2)
            elif self.host == "gideon":
                pen.lines(colour,False,[(0,5),(70,5),(84,15),(100,5),(w-100,5),(w-82,15),(w-70,5),(w,5)],2)
                pen.lines(colour,False,[(0,h-5),(w-100,h-5),(w-84,h-15),(w-70,h-5),(w,h-5)],3)
            elif self.host == "aurelia":
                pen.rect(colour,(7,7,w-14,h-14),2)
                for x in range(10,w,18):
                    pen.line("#ff943e",(x,1),(x,6),1)
                    pen.line("#ff943e",(x,h-8),(x,h-2),1)
                for x in (15,w-15):
                    for y in (15,h-15):
                        pen.rect("#ff943e",(x-9,y-1,18,2))
                        pen.rect("#ff943e",(x-1,y-9,2,18))
            return result

    iwt_directed_codes = {"nora": "E.WEISS", "vera": "V.STEIN", "mila": "M.STEIN", "laurent": "T.LAURENT", "gideon": "G.VOSS", "aurelia": "A.WEBER", "narrator": ""}

screen iwt_directed_say(who, what, actor_key="narrator"):
    $ portrait = iwt_directed_portrait(actor_key)
    $ panel_height = iwt_directed_panel_height(what,portrait,persistent.iwt_directed_large_text)
    $ scroll_id = iwt_directed_scroll_id()
    $ text_width = 850 if portrait else 990
    $ text_left = 246 if portrait else 110
    $ host_color, host_cursor = iwt_directed_host_style()
    # Scope each timer to the current native say interaction and saved cue ID.
    for cue in iwt_directed_current():
        if cue["at"] > 0 and cue["id"] not in iwt_directed_fired:
            timer (cue["at"]/1000.) action Function(iwt_directed_fire, cue["id"])
    # Preserve the original trace shapes, but lift the lower strip above the
    # reading panel so no trace line crosses body text or the scroll thumb.
    if iwt_logic_traces:
        add Transform(IwtTraceFrame(iwt_logic_traces),crop=(0,0,1280,180)) pos (0,0)
        add Transform(IwtTraceFrame(iwt_logic_traces),crop=(0,560,1280,100)) pos (0,620-panel_height)
    window:
        id "window"
        pos (0, 720-panel_height)
        xanchor 0
        yanchor 0
        xysize (1280, panel_height)
        padding (0, 0)
        margin (0, 0)
        background Solid("#060707")
        fixed:
            pos (0, 0)
            xanchor 0
            yanchor 0
            xysize (1280, panel_height)
            add IwtDirectedHostFrame(iwt_directed_host, panel_height) pos (0, 0)
            if portrait:
                add Solid("#e1e1e1") pos (36, 24) xysize (142, 142)
                add Solid("#080808") pos (37, 25) xysize (140, 140)
                add portrait pos (40, 28)
            if who:
                text who id "who" font iwt_directed_font size (20 if len(str(who))>25 else 24) color "#e1e1e1" xmaximum 700 pos ((208 if portrait else 75), 22)
            text iwt_directed_codes.get(actor_key, "") font iwt_directed_font size 19 color "#b7b9b6" pos (1100,26) xanchor 1
            text host_cursor font iwt_directed_font size 32 color host_color pos ((208 if portrait else 76), 68)
            viewport:
                id scroll_id
                pos (text_left, 66)
                xysize (text_width,panel_height-92)
                mousewheel "change"
                draggable True
                arrowkeys True
                text what id "what" font iwt_directed_font size (35 if persistent.iwt_directed_large_text else 31) color iwt_directed_line_color xmaximum text_width language "unicode"
            vbar:
                style "iwt_rehearsal_scroll"
                value YScrollValue(scroll_id)
                pos (1110,66)
                xysize (20,panel_height-92)
                unscrollable "hide"
    key "K_F3" action ToggleScreen("iwt_directed_debug")
    textbutton "下一句" id "ed_next" text_font iwt_directed_font action Return() pos (1142, 674)
    hbox:
        pos (610, 20)
        spacing 3
        textbutton "紀錄" id "ed_history" style "iwt_rehearsal_small" action ShowMenu("iwt_rehearsal_history")
        textbutton "自動" id "ed_auto" style "iwt_rehearsal_small" action Preference("auto-forward","toggle")
        textbutton "選單" id "ed_menu" style "iwt_rehearsal_small" action ShowMenu("iwt_rehearsal_pause")
        textbutton "儲存" id "ed_save" style "iwt_rehearsal_small" action FileSave(1, confirm=False)
        textbutton "讀取" id "ed_load" style "iwt_rehearsal_small" action FileLoad(1, confirm=False)
        textbutton "減動" id "ed_reduce" style "iwt_rehearsal_small" action [ToggleField(persistent, "iwt_directed_reduced"), Function(iwt_directed_refresh_quality)]
    key "K_l" action ShowMenu("iwt_rehearsal_history")
    key "K_a" action Preference("auto-forward","toggle")
    key "K_h" action HideInterface()
    key "K_F5" action FileSave(1,confirm=False)
    key "K_F9" action FileLoad(1,confirm=False)
    key "game_menu" action ShowMenu("iwt_rehearsal_pause")

init python:
    def iwt_directed_command_action(items, adapter, query):
        import re
        key=str(query).strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,32}",key):return None
        key=key.lower()
        row=next((e for e in adapter["entries"] if any(a.strip().lower()==key for a in e["aliases"])),None)
        if row is None:return None
        item=next((item for item in items if item.kwargs.get("iwt_index")==row["index"] and item.action and item.action.get_sensitive()),None)
        return item.action if item else None

screen choice(items, iwt_interaction=None):
    default ed_command = ""
    default ed_notice = ""
    default ed_alternatives = False
    if iwt_interaction:
        $ kind = iwt_interaction["kind"]
        use iwt_rehearsal_header(iwt_ui_literal(iwt_interaction["title"]),max(18,min(38,int(1080/max(1,len(iwt_interaction["title"]))))))
        text ("DOS / QUERY" if kind=="terminal" else "DOS / FILE INDEX" if kind=="investigation" else "DOS / ACADEMY SCHEDULE") pos (85,155) font iwt_directed_font size 20 color "#c4b48b"
        viewport:
            id "ed_interaction_prompt_scroll"
            pos (85,190)
            xysize (1080,104)
            mousewheel True
            draggable True
            text iwt_ui_literal(iwt_interaction["prompt"]) substitute False font iwt_directed_font size 22 color "#e9e3d5" xmaximum 1050
        vbar:
            style "iwt_rehearsal_scroll"
            pos (1175,190)
            xysize (20,104)
            value YScrollValue("ed_interaction_prompt_scroll")
        if kind == "terminal":
            $ command_action = iwt_directed_command_action(items,iwt_interaction,ed_command)
            add Solid("#050805") pos (85,306) xysize (800,58)
            text ">" pos (100,317) font iwt_directed_font size 28 color "#8ed6a5"
            input id "ed_terminal_input" value ScreenVariableInputValue("ed_command") pos (145,317) font iwt_directed_font size 26 color "#b2e6c0" length 40 allow "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ._-"
            textbutton "執行" id "ed_terminal_execute" pos (905,306) style "iwt_rehearsal_button" action (command_action if command_action is not None else SetScreenVariable("ed_notice","查無命令或目前不可用。"))
            key "K_RETURN" action (command_action if command_action is not None else SetScreenVariable("ed_notice","查無命令或目前不可用。"))
            text ed_notice substitute False pos (85,372) font iwt_directed_font size 19 color "#d2a47d"
            textbutton ("隱藏替代文字" if ed_alternatives else "顯示可選文字") id "ed_terminal_alternatives" pos (850,370) style "iwt_rehearsal_small" action ToggleScreenVariable("ed_alternatives")
            $ top = 425
        else:
            $ top = 310
            if kind == "investigation" and iwt_interaction.get("evidence"):
                textbutton "查看證物" id "ed_evidence_open" pos (960,145) style "iwt_rehearsal_small" action Show("iwt_directed_evidence",adapter=iwt_interaction)
    else:
        $ kind = ""
        $ top = 180 if len(items)>4 else 310
    if kind != "terminal" or ed_alternatives:
        viewport:
            id "ed_choice_scroll"
            pos (90,top)
            xysize (1060,690-top)
            mousewheel True
            draggable True
            arrowkeys True
            vbox:
                spacing 12
                for item in items:
                    textbutton item.caption action item.action style "iwt_rehearsal_button" text_size 27 xsize 1040 text_xmaximum 1000
        vbar:
            style "iwt_rehearsal_scroll"
            pos (1160,top)
            xysize (20,690-top)
            value YScrollValue("ed_choice_scroll")
            unscrollable "hide"

init python:
    def iwt_directed_evidence_aligned(paths):
        # The editor never stretches one source onto a different source canvas.
        if len(paths)!=2 or not all(paths):return False
        if not all(p.lower().endswith((".png",".webp",".jpg",".jpeg")) for p in paths):return False
        try:
            a,b=(renpy.image_size(p) for p in paths)
            return a==b and a[0]>0 and a[1]>0
        except Exception:
            return False

style iwt_evidence_opacity:
    bar_vertical False
    bar_invert False
    left_bar Solid("#637f68")
    right_bar Solid("#2a342c")
    thumb Transform(Solid("#efe6c6"),xysize=(20,24))
    hover_thumb Transform(Solid("#ffffff"),xysize=(20,24))

screen iwt_directed_evidence(adapter):
    modal True
    zorder 210
    default overlay = False
    default mix = .5
    $ records = adapter.get("evidence",[])
    $ paths = [iwt_directed_media_path(item["asset"]) for item in records]
    $ aligned = iwt_directed_evidence_aligned(paths)
    use iwt_rehearsal_header("證物檢視｜唯讀")
    text "不會改變旗標或選擇；未核准素材不補造。" font iwt_directed_font size 19 pos (85,155) color "#c4b48b"
    if len(records)==2:
        if aligned:
            textbutton ("並排檢視" if overlay else "同尺寸疊圖") id "ed_evidence_overlay" style "iwt_rehearsal_small" pos (970,150) action ToggleScreenVariable("overlay")
        else:
            text "缺件或原尺寸不同，僅並排。" font iwt_directed_font size 18 pos (800,160) color "#d3a07f"
    if overlay and aligned:
        add Solid("#0a0e0c") pos (135,208) xysize (1010,324)
        add Transform(paths[0],xysize=(1000,320),fit="contain") pos (140,210)
        add Transform(paths[1],xysize=(1000,320),fit="contain",alpha=mix) pos (140,210)
        text iwt_ui_literal(records[0]["title"]) substitute False font iwt_directed_font size 18 xmaximum 430 pos (145,540)
        text iwt_ui_literal(records[1]["title"]) substitute False font iwt_directed_font size 18 xmaximum 430 xpos 1138 ypos 540 xanchor 1.0
        bar id "ed_evidence_mix" style "iwt_evidence_opacity" value ScreenVariableValue("mix",1.0,step=.05) pos (250,605) xysize (780,26)
        text ("%.0f%%" % (mix*100)) font iwt_directed_font size 20 pos (1048,604)
    else:
        for n,item in enumerate(records):
            $ x = 365 if len(records)==1 else 85+n*560
            $ notes_id = "ed_evidence_note_%d" % n
            text iwt_ui_literal(item["title"]) substitute False font iwt_directed_font size (18 if len(item["title"])>28 else 22) xmaximum 535 pos (x,190)
            add Solid("#070b08") pos (x,252) xysize (550,274)
            if paths[n]:
                add Transform(paths[n],xysize=(540,266),fit="contain") pos (x+5,256)
            else:
                text "圖片缺件／未核准" font iwt_directed_font size 23 color "#c0a587" pos (x+120,350)
            viewport:
                id notes_id
                pos (x+5,535)
                xysize (515,95)
                mousewheel True
                draggable True
                text iwt_ui_literal(item["note"]) substitute False font iwt_directed_font size 19 xmaximum 510 pos (0,0)
            vbar:
                style "iwt_rehearsal_scroll"
                pos (x+530,535)
                xysize (14,95)
                value YScrollValue(notes_id)
    textbutton "返回分支" id "ed_evidence_close" style "iwt_rehearsal_button" pos (1010,650) action Hide("iwt_directed_evidence")
    key "game_menu" action Hide("iwt_directed_evidence")


label after_load:
    $ iwt_directed_restore()
    return


screen iwt_directed_debug():
    zorder 180
    key "K_F3" action Hide("iwt_directed_debug")
    frame:
        pos (14, 14)
        xysize (660, 520)
        background Solid("#101510ef")
        padding (18, 14)
        vbox:
            spacing 8
            text "IWT / DEVELOPMENT DEBUG (F3)" size 25 color "#c4b48b"
            text ("Page: " + repr(iwt_directed_page)) size 18
            text ("Display: " + ("performance" if persistent.iwt_directed_performance else "reduced" if persistent.iwt_directed_reduced else "normal")) size 16
            text ("Flags: " + repr(iwt_logic_flags).replace("{", "{{")) size 18 xmaximum 620
            text ("Traces: " + repr(iwt_logic_traces)) size 18 xmaximum 620
            text ("Composition: " + str(iwt_directed_comp)) size 18
            text ("Camera: " + repr(iwt_directed_camera)) size 18
            text ("Effect: " + str(iwt_directed_effect["mode"])) size 18
            text ("Motion actors: " + repr(tuple(iwt_directed_motions.keys()))) size 16
            text ("Lit actors: " + repr(tuple(iwt_directed_actor_lights.keys()))) size 16
            text ("Loops: " + repr(tuple(iwt_directed_loops.keys()))) size 18
            text ("Fired: " + repr(iwt_directed_fired)) size 18 xmaximum 620
            viewport:
                ymaximum 130
                mousewheel True
                text ("\n".join("%s: %s" % entry for entry in iwt_directed_log[-12:])) size 16
            textbutton "Close" id "ed_debug_close" action Hide("iwt_directed_debug")
