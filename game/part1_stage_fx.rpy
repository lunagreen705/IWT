# Approved B60/B63 procedural stage effects for the Part 1 native reader.
# Geometry, palettes, seeds, opacity and cadence are the existing directed
# rehearsal implementation (tools/directed_runtime.rpy), copied with a
# distinct prefix so the isolated rehearsal keeps its own state.
# No generated graphics, actor flags, relationship/trace state or script text.
default iwt_part1_stage_fx = ("off", 0.0)
default iwt_part1_beat_fx = ("off", 0.0)
default iwt_part1_stage_fx_epoch = 0.0
default iwt_part1_beat_fx_epoch = 0.0
default iwt_part1_stage_fx_restored = False

init python:
    import math as iwt_p1_fx_math

    def iwt_p1_fx_rand(n):
        x = (n+0x9e3779b9) & 0xffffffff
        x = ((x ^ (x >> 16))*0x7feb352d) & 0xffffffff
        x = ((x ^ (x >> 15))*0x846ca68b) & 0xffffffff
        return (x ^ (x >> 16))/4294967296.

    def iwt_p1_fx_seeds(count):
        return tuple((iwt_p1_fx_rand(i*11+3)*1280, iwt_p1_fx_rand(i*11+5)*720, iwt_p1_fx_rand(i*11+7)) for i in range(count))

    def iwt_p1_fx_primitives(mode, particles, t, traces=()):
        # Geometry is identical to the original effect. No rendered surfaces or
        # engine objects are cached: only small numeric tuples.
        if mode in ("paper_dust","window_light","trace_echo","nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward"):
            return iwt_p1_fx_narrative(mode,particles,t,traces)
        ops = []
        for i, (x0, y0, v) in enumerate(particles):
            if mode == "rain":
                x, y = (x0+t*(24+v*28))%1280, (y0+t*(175+v*120))%720
                ops.append(("line","#a7b9c3",(int(x),int(y)),(int(x-6-v*8),int(y+12+v*16)),1))
            elif mode == "snow":
                x, y = (x0+iwt_p1_fx_math.sin(t*.8+v*6)*18)%1280, (y0+t*(22+v*26))%720
                ops.append(("circle","#dfe4e2",(int(x),int(y)),max(1,int(1+v*2))))
            elif mode == "grain":
                tick=int(t*8);x=iwt_p1_fx_rand(i*19+tick*953+17)*1280;y=iwt_p1_fx_rand(i*19+tick*953+31)*720
                ops.append(("rect","#d8d5c8" if i%2 else "#6c6960",(int(x),int(y),max(1,int(1+v*2)),max(1,int(1+v*2)))))
            elif mode == "anomaly":
                tick=int(t*2);x=iwt_p1_fx_rand(i*31+tick*71+9)*1280*.6;y=iwt_p1_fx_rand(i*31+tick*71+15)*720
                ops.append(("rect","#9cb4ad",(int(x),int(y),int(60+v*280),max(1,int(1+v*3)))))
        return tuple(ops)

    def iwt_p1_fx_narrative(mode,particles,t,traces=()):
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

    def iwt_p1_fx_count(mode,strength,traces=()):
        if strength<=0: return 0
        if mode in ("window_light","nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward"):return 1
        if mode=="trace_echo":return int(any(a in traces for a in ("vera","mila","laurent","gideon","aurelia")))
        return int({"rain":90,"snow":55,"grain":220,"anomaly":6,"paper_dust":32}.get(mode,0)*strength+.5)

    def iwt_p1_fx_alpha(mode,strength):
        return {"rain":.08+.14*strength,"snow":.12+.16*strength,"grain":.07+.10*strength,"anomaly":.06+.13*strength,
                "paper_dust":.06+.12*strength,"window_light":.035+.085*strength,"trace_echo":.08+.14*strength, **{m:.04+.08*strength for m in ("nora_observe","nora_reciprocal","aurelia_outward","aurelia_inward")}}.get(mode,0.)

    def iwt_p1_fx_tick(mode,t,reduced):
        if reduced:
            return ("static",0)
        frequency={"grain":8,"anomaly":2,"paper_dust":12,"window_light":4,"trace_echo":4,"nora_observe":4,"nora_reciprocal":4,"aurelia_outward":4,"aurelia_inward":4}.get(mode)
        return (mode,int(t*frequency)) if frequency else None

    def iwt_p1_fx_delay(mode,t,reduced,count):
        if reduced or not count:
            return None
        frequency={"grain":8,"anomaly":2,"paper_dust":12,"window_light":4,"trace_echo":4,"nora_observe":4,"nora_reciprocal":4,"aurelia_outward":4,"aurelia_inward":4}.get(mode)
        return max(.001,(int(t*frequency)+1)/float(frequency)-t) if frequency else 1./24

    # Part 1's formal allowlist is intentionally smaller than the B60/B63
    # rehearsal library. Each operation must match the exact reviewed scene
    # symbol, original catalog asset ID and registered path. New scenes fail
    # closed; no image lookup from an arbitrary authored path.
    iwt_part1_ambient_fx_limits = {
        "rain": .40,
        "paper_dust": .55,
        "window_light": .60,
        "grain": .30,
    }
    iwt_part1_beat_fx_limits = {
        "aurelia_outward": .35,
        "nora_reciprocal": .30,
        "aurelia_inward": .35,
    }
    iwt_part1_stage_fx_scenes = {
        "grain": ("bg_old_wing_archive_hall", "bg_old_wing_archive_hall", "art/stage/bg_old_wing_archive_hall.png"),
        "window_light": ("bg_gothic_clear_window", "bg_gothic_clear_window", "art/stage/bg_gothic_clear_window.webp"),
        "rain": ("bg_old_attic_night_lamp", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "paper_dust": ("bg_old_attic_dusk_sun", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "aurelia_outward": ("bg_old_attic_dusk_sun", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "nora_reciprocal": ("bg_old_attic_night_lamp", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "aurelia_inward": ("bg_old_attic_dark_alone", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
    }
    iwt_part1_fx_off = ("off", 0.0)

    def iwt_part1_stage_fx_scene_matches(mode, background=None):
        expected = iwt_part1_stage_fx_scenes.get(mode) if isinstance(mode, str) else None
        if not expected:
            return False
        scene, asset, path = expected
        return bool(store.iwt_part1_scene_symbol == scene and store.iwt_part1_bg == asset
                    and iwt_catalog.get(asset) == path and (background is None or background == path)
                    and renpy.loadable(path))

    def iwt_part1_stage_fx_valid(mode, strength, limits):
        return (isinstance(mode, str) and type(strength) in (int, float) and iwt_p1_fx_math.isfinite(strength)
                and ((mode == "off" and strength == 0)
                     or (mode in limits and 0 < strength <= limits[mode])))

    def iwt_part1_set_stage_fx(channel, mode, strength):
        # Reject invalid values by turning only the requested channel off,
        # not by silently clamping them into a visible author cue.
        if channel == "stage_fx":
            state_name, epoch_name, limits = "iwt_part1_stage_fx", "iwt_part1_stage_fx_epoch", iwt_part1_ambient_fx_limits
        elif channel == "beat_fx":
            state_name, epoch_name, limits = "iwt_part1_beat_fx", "iwt_part1_beat_fx_epoch", iwt_part1_beat_fx_limits
        else:
            return False
        if mode is None:
            mode = "off"
        valid = (isinstance(mode, str) and iwt_part1_stage_fx_valid(mode, strength, limits)
                 and (mode == "off" or iwt_part1_stage_fx_scene_matches(mode)))
        new = (mode, float(strength)) if valid else iwt_part1_fx_off
        if getattr(store, state_name, iwt_part1_fx_off) != new:
            setattr(store, state_name, new)
            setattr(store, epoch_name, renpy.get_game_runtime() if new[0] != "off" else 0.0)
        return valid

    def iwt_part1_atmosphere(mode, strength):
        return iwt_part1_set_stage_fx("stage_fx", mode, strength)

    def iwt_part1_effective_stage_fx():
        # A single effect at a time: one authored spiritual beat temporarily
        # supersedes the scene atmosphere, which resumes after beat_done.
        beat = store.iwt_part1_beat_fx
        if isinstance(beat, tuple) and len(beat) == 2 and iwt_part1_stage_fx_valid(*beat, iwt_part1_beat_fx_limits) and beat[0] != "off":
            return beat
        stage = store.iwt_part1_stage_fx
        if isinstance(stage, tuple) and len(stage) == 2 and iwt_part1_stage_fx_valid(*stage, iwt_part1_ambient_fx_limits):
            return stage
        return iwt_part1_fx_off

    def iwt_part1_stage_fx_quiet():
        return bool(iwt_part1_motion_quiet() or store.iwt_part1_stage_fx_restored)

    def iwt_part1_stage_fx_bottom(reading_top, opening=False, art_only=False):
        # Opening body starts at y=207, or later for explicit text geometry;
        # never place ambient effects within the reading area. In ordinary
        # chapters the panel's actual font-dependent top defines the crop.
        if art_only:
            return 101
        return min(int(reading_top), 196 if opening else 636)

    def iwt_part1_stage_fx_visible(reading_top, opening=False, art_only=False, background=None):
        mode, strength = iwt_part1_effective_stage_fx()
        if (mode == "off" or art_only or renpy.is_skipping()
                or iwt_part1_stage_fx_bottom(reading_top, opening, art_only) <= 101
                or store.iwt_part1_blueprints in ("dual", "highlight")
                or store.iwt_part1_effect in ("gold_align", "clock_shift")
                or store.iwt_part1_dos
                or (opening and (store.iwt_part1_opening_page < 20 or store.iwt_part1_text_fx_kind in ("rise", "seek")))):
            return False
        return iwt_part1_stage_fx_scene_matches(mode, background)

    def iwt_part1_stage_fx_phase(mode):
        epoch = store.iwt_part1_beat_fx_epoch if mode in iwt_part1_beat_fx_limits else store.iwt_part1_stage_fx_epoch
        # The native game runtime excludes menus. A saved page may restore
        # the effect type, not a stale animation timestamp.
        return 0.0 if iwt_part1_stage_fx_quiet() else max(0.0, renpy.get_game_runtime() - epoch)

    def iwt_part1_stage_fx_clip_ops(mode, ops):
        if mode == "window_light":
            # The approved neutral Gothic window is centred rather than on
            # the right of the stock rehearsal stage. Translate the four
            # original lines together onto its right-hand glazing; no shape,
            # intensity or palette change. The render crop still ends y196.
            return tuple((kind,color,(a[0]-480,a[1]),(b[0]-480,b[1]),width)
                         for kind,color,a,b,width in ops)
        if mode != "rain":
            return ops
        # Only the glass of the reviewed attic night plate, not room or
        # characters. The uncropped 1672x941 original is scaled to 1280x720.
        # Map each existing B60 stroke to a local repeating window domain
        # (the domain edges lie outside the glass), preserving its exact
        # length, slope, seed, time sampling, count and alpha. This avoids
        # an almost-empty frame at the same restrained .22 strength.
        def glass(point):
            x, y = point
            return ((x-1120)/112.0)**2 + ((y-134)/112.0)**2 <= 1.0
        localized = []
        for kind,color,a,b,width in ops:
            q = (950+a[0]%340, -30+a[1]%320)
            r = (q[0]+b[0]-a[0], q[1]+b[1]-a[1])
            if glass(q) and glass(r):
                localized.append((kind,color,q,r,width))
        return tuple(localized)

    class IwtPart1StageFx(renpy.Displayable):
        def __init__(self, mode, intensity, bottom, phase=0.0, **kwargs):
            super().__init__(**kwargs)
            limits = {**iwt_part1_ambient_fx_limits, **iwt_part1_beat_fx_limits}
            self.mode, self.intensity = (mode, intensity) if iwt_part1_stage_fx_valid(mode, intensity, limits) else iwt_part1_fx_off
            self.bottom = max(102, min(636, int(bottom)))
            self.phase = max(0., float(phase)) if iwt_p1_fx_math.isfinite(phase) else 0.0
            # Preserve the whole B63 shape on large-font plates by lifting
            # the stock geometry together, never scaling/recoloring it.
            self.lift = max(0, 326-self.bottom) if self.mode in iwt_part1_beat_fx_limits else 0
            self.particles = iwt_p1_fx_seeds(iwt_p1_fx_count(self.mode, self.intensity))
            self.last_tick = None
            self.last_ops = ()

        def render(self, width, height, st, at):
            full = renpy.Render(1280, 720)
            c = full.canvas()
            quiet = iwt_part1_stage_fx_quiet()
            t = 0.0 if quiet else self.phase + st
            tick = iwt_p1_fx_tick(self.mode, t, quiet)
            if tick is None or tick != self.last_tick:
                ops = iwt_p1_fx_primitives(self.mode, self.particles, t) if self.particles else ()
                self.last_ops = iwt_part1_stage_fx_clip_ops(self.mode, ops)
                self.last_tick = tick
            for kind,*args in self.last_ops:
                getattr(c,kind)(*args)
            delay = iwt_p1_fx_delay(self.mode, t, quiet, len(self.particles))
            if delay is not None:
                renpy.redraw(self, delay)
            # Real rendered crop, not just a paint-order convention. The
            # widget is positioned at y=101 and can never touch text/header.
            return full.subsurface((0,101+self.lift,1280,self.bottom-101))
