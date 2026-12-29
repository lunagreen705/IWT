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
# Presentation evidence is route-local, not affection, a coloured trace,
# or a plot flag. The generated Start clears these two evidence tuples.
default iwt_part1_visited_echo = ()
default iwt_part1_reverse_marks = ()
default iwt_part1_trace_targets = ()
default iwt_part1_reverse_target = None
default iwt_part1_reverse_event = None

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
        "snow": .35,
    }
    iwt_part1_beat_fx_limits = {
        "aurelia_outward": .35,
        "nora_reciprocal": .30,
        "aurelia_inward": .35,
        "anomaly": .25,
        "trace_echo": .50,
        "nora_observe": .35,
        "nora_reverse": .30,
    }
    iwt_part1_stage_fx_scenes = {
        "grain": ("bg_old_wing_archive_hall", "bg_old_wing_archive_hall", "art/stage/bg_old_wing_archive_hall.png"),
        "window_light": ("bg_gothic_clear_window", "bg_gothic_clear_window", "art/stage/bg_gothic_clear_window.webp"),
        "rain": ("bg_old_attic_night_lamp", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "paper_dust": ("bg_old_attic_dusk_sun", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "aurelia_outward": ("bg_old_attic_dusk_sun", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "nora_reciprocal": ("bg_old_attic_night_lamp", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "aurelia_inward": ("bg_old_attic_dark_alone", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        "nora_observe": ("bg_old_archive_door_night", "bg_old_archive_door_night", "art/stage/bg_old_archive_door_night.png"),
        "trace_echo": ("bg_old_attic_dusk_sun", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
    }
    # Snow has no approved canonical winter scene in the autumn Part 1.
    # The independent native study is available now; future winter cues
    # must register an exact reviewed scene/asset here before activation.
    iwt_part1_reverse_events = {
        ("aurelia", "attic_tea_response"): ("第2章", "bg_old_attic_night_lamp", "01", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        ("vera", "safe_to_speak"): ("第6章", "bg_archive_back_corridor_overcast", "02", None, None),
        ("laurent", "exchange_choice"): ("第12章", "bg_main_office_corridor_afternoon", "04", None, None),
        ("aurelia", "review_vow_button"): ("第13章", "bg_old_attic_night_lamp", "01", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
        ("aurelia", "review_vow_w17"): ("第13章", "bg_old_attic_night_lamp", "01", "bg_old_attic_night_lamp", "art/stage/bg_old_attic_night_lamp.png"),
    }
    iwt_part1_fx_actor_codes = {
        "vera": ("維拉", "02 / V.STEIN"),
        "mila": ("米拉", "03 / M.STEIN"),
        "laurent": ("洛朗", "04 / T.LAURENT"),
        "gideon": ("基甸", "05 / G.VOSS"),
        "aurelia": ("奧蕾莉亞", "06 / A.WEBER"),
    }
    iwt_part1_fx_off = ("off", 0.0)

    def iwt_part1_fx_known_actor(actor):
        if not isinstance(actor,str) or actor not in iwt_part1_fx_actor_codes:
            return False
        code = iwt_part1_fx_actor_codes[actor][1][:2]
        seen = tuple(getattr(store, "iwt_part1_scene_speakers", ()))
        return bool(actor in seen or (actor == "mila" and "mira" in seen)
                    or str(getattr(store, "iwt_part1_view", "")).startswith(code))

    def iwt_part1_fx_at(chapter, scene, view):
        return (str(getattr(store, "iwt_part1_title", "")).startswith(chapter + " ")
                and store.iwt_part1_scene_symbol == scene
                and str(getattr(store, "iwt_part1_view", "")).startswith(view))

    def iwt_part1_reverse_event_matches(actor, event, background=None):
        spec = iwt_part1_reverse_events.get((actor,event)) if isinstance(actor,str) and isinstance(event,str) else None
        if not spec:
            return False
        chapter, scene, view, asset, path = spec
        # The two finale responses must match the existing authored branch,
        # not merely the same scene and known actor. No new flag is written.
        if event in ("review_vow_button","review_vow_w17"):
            button = getattr(store,"flag_ch06_button_vow",False) is True
            w17 = getattr(store,"flag_ch06_w17_vow",False) is True
            if (button,w17) != ((True,False) if event=="review_vow_button" else (False,True)):
                return False
        if not (iwt_part1_fx_at(chapter, scene, view) and iwt_part1_fx_known_actor(actor)):
            return False
        if path is None:
            # Explicit POV on a missing plate: only identity/header mark.
            return store.iwt_part1_bg is None and background is None
        return bool(store.iwt_part1_bg == asset and iwt_catalog.get(asset) == path
                    and (background is None or path == background) and renpy.loadable(path))

    def iwt_part1_anomaly_scene_matches():
        # Approved abstract mental DOS cue, deliberately not a fake plate.
        return iwt_part1_fx_at("第11章", "bg_courtyard_greenhouse_afternoon", "01") and store.iwt_part1_bg is None

    def iwt_part1_stage_fx_scene_matches(mode, background=None):
        if mode == "nora_reverse":
            actor = getattr(store,"iwt_part1_reverse_target",None)
            event = getattr(store,"iwt_part1_reverse_event",None)
            return bool(iwt_part1_reverse_event_matches(actor,event,background)
                        and iwt_part1_reverse_events[(actor,event)][4] is not None)
        if mode == "anomaly":
            return iwt_part1_anomaly_scene_matches() and background is None
        if mode == "nora_observe" and not iwt_part1_fx_at("第1章","bg_old_archive_door_night","01"):
            return False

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
        valid = (isinstance(mode, str) and mode != "nora_reverse"
                 and iwt_part1_stage_fx_valid(mode, strength, limits)
                 and (mode == "off" or iwt_part1_stage_fx_scene_matches(mode)))
        if channel == "beat_fx":
            store.iwt_part1_reverse_target = None
            store.iwt_part1_reverse_event = None
            store.iwt_part1_trace_targets = ()
            if mode == "trace_echo" and valid:
                # Generic future trace cues use genuine obtained traces only.
                store.iwt_part1_trace_targets = tuple(a for a in getattr(store,"iwt_traces",())
                    if a in iwt_part1_fx_actor_codes and iwt_part1_fx_known_actor(a))
                valid = bool(store.iwt_part1_trace_targets)
        new = (mode, float(strength)) if valid else iwt_part1_fx_off
        if getattr(store, state_name, iwt_part1_fx_off) != new:
            setattr(store, state_name, new)
            setattr(store, epoch_name, renpy.get_game_runtime() if new[0] != "off" else 0.0)
        return valid

    def iwt_part1_record_memory(actor, event):
        # Exact compiler cue follows the completed Ch1 invitation. Identity
        # was already spoken; this is a witnessed line, NOT acquired colour.
        if ((actor,event) != ("aurelia","first_tea_invite")
                or not iwt_part1_fx_at("第1章","cg_ch01_aurelia_catch","01")
                or not iwt_part1_fx_known_actor(actor)):
            return False
        evidence = (actor,event)
        if evidence not in store.iwt_part1_visited_echo:
            store.iwt_part1_visited_echo += (evidence,)
        return True

    def iwt_part1_trace_memory(actor, event):
        # Ch5 exact recall may echo only the actual prior witnessed response.
        iwt_part1_set_stage_fx("beat_fx","off",0)
        if ((actor,event) != ("aurelia","first_tea_invite")
                or (actor,event) not in store.iwt_part1_visited_echo
                or not iwt_part1_fx_at("第5章","bg_old_attic_dusk_sun","01")
                or not iwt_part1_fx_known_actor(actor)
                or not iwt_part1_stage_fx_scene_matches("trace_echo")):
            return False
        store.iwt_part1_trace_targets = (actor,)
        store.iwt_part1_beat_fx = ("trace_echo", .30)
        store.iwt_part1_beat_fx_epoch = renpy.get_game_runtime()
        return True

    def iwt_part1_reverse_fx(actor, event):
        iwt_part1_set_stage_fx("beat_fx","off",0)
        if not iwt_part1_reverse_event_matches(actor,event):
            return False
        store.iwt_part1_reverse_target, store.iwt_part1_reverse_event = actor,event
        store.iwt_part1_beat_fx = ("nora_reverse", .18)
        store.iwt_part1_beat_fx_epoch = renpy.get_game_runtime()
        return True

    def iwt_part1_record_reverse(actor, event):
        # Only the matching live cue may record a completed response. An
        # interrupted or unrelated cue cannot manufacture future evidence.
        if (store.iwt_part1_beat_fx != ("nora_reverse", .18)
                or (store.iwt_part1_reverse_target,store.iwt_part1_reverse_event) != (actor,event)
                or not iwt_part1_reverse_event_matches(actor,event)):
            return False
        evidence=(actor,event)
        if evidence not in store.iwt_part1_reverse_marks:
            store.iwt_part1_reverse_marks += (evidence,)
        return True

    def iwt_part1_reverse_ui_visible():
        actor = getattr(store,"iwt_part1_reverse_target",None)
        event = getattr(store,"iwt_part1_reverse_event",None)
        return bool(store.iwt_part1_beat_fx == ("nora_reverse", .18)
                    and not renpy.is_skipping()
                    and store.iwt_part1_blueprints not in ("dual","highlight")
                    and store.iwt_part1_effect not in ("gold_align","clock_shift")
                    and iwt_part1_reverse_event_matches(actor,event))

    def iwt_part1_anomaly_ui_visible():
        return bool(iwt_part1_effective_stage_fx()[0] == "anomaly"
                    and not renpy.is_skipping() and iwt_part1_anomaly_scene_matches()
                    and store.iwt_part1_blueprints not in ("dual","highlight")
                    and store.iwt_part1_effect not in ("gold_align","clock_shift"))

    def iwt_part1_stage_fx_alpha(mode, strength):
        # The reverse overlay is composed from stock B63 cold-white paths
        # and existing B60 actor glyphs at the same one-beat opacity policy.
        return iwt_p1_fx_alpha("nora_reciprocal" if mode=="nora_reverse" else mode,strength)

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
        if mode == "anomaly":
            return False  # the exact dark DOS marker has its own UI layer
        if mode == "trace_echo" and not getattr(store,"iwt_part1_trace_targets",()):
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

    def iwt_part1_translate_ops(ops, dx=0, dy=0):
        result=[]
        for kind,color,*args in ops:
            if kind=="line":
                a,b,width=args
                result.append((kind,color,(a[0]+dx,a[1]+dy),(b[0]+dx,b[1]+dy),width))
            elif kind=="circle":
                a,r=args
                result.append((kind,color,(a[0]+dx,a[1]+dy),r))
            elif kind=="rect":
                x,y,w,h=args[0]
                result.append((kind,color,(x+dx,y+dy,w,h)))
        return tuple(result)

    def iwt_part1_ops_bounds(ops):
        xs,ys=[],[]
        for kind,color,*args in ops:
            if kind=="line":
                a,b,w=args
                for x,y in (a,b):
                    xs.extend((x-w,x+w));ys.extend((y-w,y+w))
            elif kind=="circle":
                (x,y),r=args
                xs.extend((x-r,x+r));ys.extend((y-r,y+r))
            elif kind=="rect":
                x,y,w,h=args[0]
                xs.extend((x,x+w));ys.extend((y,y+h))
        return (min(xs),min(ys),max(xs),max(ys)) if xs else (0,0,0,0)

    def iwt_part1_fit_actor_ops(ops,bottom):
        # Keep original shape, moving only its position if a large reader
        # plate would crop it. Independent target symbols never overlap the
        # dialogue area or hide an originally complete glyph.
        if not ops:
            return ()
        _,y0,_,y1=iwt_part1_ops_bounds(ops)
        dy=min(0,bottom-8-y1)
        if y0+dy<109:
            dy=109-y0
        return iwt_part1_translate_ops(ops,dy=dy)

    def iwt_part1_target_glyph(actor,t,frame=None):
        if actor not in iwt_part1_fx_actor_codes:
            return ()
        base=iwt_p1_fx_primitives("trace_echo",iwt_p1_fx_seeds(1),t,(actor,))
        # Aurelia's canonical orange scene must not suddenly display a
        # new purple state; preserve whichever existing authored frame is
        # active. Preview without a story frame shows her approved dual glyph.
        if actor=="aurelia" and frame=="aurelia_orange":
            base=tuple(op for op in base if op[1]=="#ff943e")
        elif actor=="aurelia" and frame in ("aurelia_violet","aurelia_deep"):
            base=tuple(op for op in base if op[1]=="#c387ff")
        return base

    def iwt_part1_reverse_ops(actor,t,frame=None):
        base=iwt_part1_target_glyph(actor,t,frame)
        if not base:
            return ()
        x0,y0,x1,y1=iwt_part1_ops_bounds(base)
        # Select the existing B63 open cold-white direction on the target's
        # side and align its outer endpoint to the original colour glyph.
        # No colour is erased or reassigned; this is a temporary overlay.
        white=iwt_p1_fx_primitives("nora_reciprocal",iwt_p1_fx_seeds(1),t)
        arm=white[2:4] if x1<640 else white[4:6]
        end=arm[-1][3]
        overlay=iwt_part1_translate_ops(arm,dx=(x0+x1)//2-end[0],dy=(y0+y1)//2-end[1])
        return base+overlay

    def iwt_part1_stage_fx_ops(mode,particles,t,bottom,trace_targets=(),target=None,preview=False,frame=None):
        if mode=="nora_reverse":
            return iwt_part1_fit_actor_ops(iwt_part1_reverse_ops(target,t,frame),bottom)
        if mode=="trace_echo":
            # Fit each actually witnessed/obtained identity separately.
            return tuple(op for a in trace_targets if a in iwt_part1_fx_actor_codes
                         for op in iwt_part1_fit_actor_ops(iwt_part1_target_glyph(a,t,None if preview else frame),bottom))
        raw=iwt_p1_fx_primitives(mode,particles,t) if particles else ()
        if preview:
            return raw
        if mode=="nora_observe":
            # Upper and lower open brackets keep stock geometry intact.
            return raw[:4]+iwt_part1_translate_ops(raw[4:],dy=-max(0,404-bottom))
        if mode=="anomaly":
            # Only the tiny native DOS upper-edge marks of the missing-plate
            # mental passage, rather than a fabricated scene image.
            return tuple((kind,color,(x,104+y%20,w,h)) for kind,color,(x,y,w,h) in raw)
        return iwt_part1_stage_fx_clip_ops(mode,raw)

    class IwtPart1ReverseBadge(renpy.Displayable):
        def __init__(self,target,frame=None,**kwargs):
            super().__init__(**kwargs)
            self.target,self.frame=target,frame

        def render(self,width,height,st,at):
            # Small semantic header mark; no new art or actor state.
            ops=iwt_part1_reverse_ops(self.target,0.0,self.frame)
            x0,y0,x1,y1=iwt_part1_ops_bounds(ops)
            result=renpy.Render(max(1,x1-x0+4),max(1,y1-y0+4))
            pen=result.canvas()
            for kind,color,*args in iwt_part1_translate_ops(ops,2-x0,2-y0):
                # Original target palette remains visible. Cold white
                # overlay is translucent, not a new permanent colour.
                getattr(pen,kind)(("#e6e4dba8" if color=="#e6e4db" else color),*args)
            return result

    class IwtPart1StageFx(renpy.Displayable):
        def __init__(self, mode, intensity, bottom, phase=0.0, trace_targets=(), target=None, preview=False, study_motion=False, frame=None, **kwargs):
            super().__init__(**kwargs)
            limits = {**iwt_part1_ambient_fx_limits, **iwt_part1_beat_fx_limits}
            self.mode, self.intensity = (mode, intensity) if iwt_part1_stage_fx_valid(mode, intensity, limits) else iwt_part1_fx_off
            self.bottom = max(102, min(636, int(bottom)))
            self.phase = max(0., float(phase)) if iwt_p1_fx_math.isfinite(phase) else 0.0
            self.trace_targets = tuple(a for a in trace_targets if a in iwt_part1_fx_actor_codes)
            self.target = target if target in iwt_part1_fx_actor_codes else None
            self.preview,self.study_motion,self.frame=bool(preview),bool(study_motion),frame
            # Preserve stock B63 shape; other modes fit their actor glyphs
            # and observation corners individually before rendering.
            self.lift = max(0, 326-self.bottom) if self.mode in ("aurelia_outward","nora_reciprocal","aurelia_inward") else 0
            stock = "nora_reciprocal" if self.mode=="nora_reverse" else self.mode
            self.particles = iwt_p1_fx_seeds(iwt_p1_fx_count(stock,self.intensity,self.trace_targets))
            self.last_tick = None
            self.last_ops = ()

        def render(self, width, height, st, at):
            full = renpy.Render(1280, 720)
            c = full.canvas()
            quiet = (not self.study_motion or persistent.iwt_reduced) if self.preview else iwt_part1_stage_fx_quiet()
            t = 0.0 if quiet else self.phase + st
            stock = "nora_reciprocal" if self.mode=="nora_reverse" else self.mode
            tick = iwt_p1_fx_tick(stock,t,quiet)
            if tick is None or tick != self.last_tick:
                self.last_ops = iwt_part1_stage_fx_ops(self.mode,self.particles,t,self.bottom,self.trace_targets,self.target,self.preview,self.frame)
                self.last_tick = tick
            for kind,*args in self.last_ops:
                getattr(c,kind)(*args)
            delay=iwt_p1_fx_delay(stock,t,quiet,len(self.particles))
            if delay is not None:
                renpy.redraw(self,delay)
            return full.subsurface((0,101+self.lift,1280,self.bottom-101))

    # Native independent study, never uses a save, scene symbol, iwt_traces
    # or reverse evidence. Sample selections are screen-local and labelled.
    iwt_part1_study_modes = (
        ("rain","雨",.30),("snow","雪",.35),("grain","膠片",.22),
        ("anomaly","微異常",.25),("paper_dust","紙塵",.35),("window_light","窗光",.35),
        ("trace_echo","留痕回響",.35),("nora_observe","無色觀測",.30),
        ("nora_reciprocal","雙向影響",.28),("aurelia_outward","向外連結",.30),
        ("aurelia_inward","向內收束",.30),("nora_reverse","反向印記",.28),
    )

    def iwt_part1_study_visible(mode,traces,target):
        if mode not in tuple(row[0] for row in iwt_part1_study_modes):
            return False
        if mode=="trace_echo":
            return any(a in iwt_part1_fx_actor_codes for a in traces)
        if mode=="nora_reverse":
            return target in iwt_part1_fx_actor_codes
        return True

    def iwt_part1_study_toggle(traces,actor):
        if actor not in iwt_part1_fx_actor_codes:
            return traces
        return tuple(a for a in traces if a!=actor) if actor in traces else traces+(actor,)

screen iwt_part1_vfx_study():
    tag menu
    default study_mode = "snow"
    default study_strength = .35
    default study_traces = ()
    default study_target = "aurelia"
    default study_motion = False
    default study_contrast = True
    add Solid("#090D10")
    text "程序 VFX 試演" pos (72,28) font lamp_font size 35 color "#EDF1F3"
    text "非正史樣本  /  不改遊戲進度、留痕或角色顏色" pos (73,76) font lamp_font size 19 color "#A9B2B9"
    add Solid("#516168") pos (72,105) xysize (1136,1)
    add Solid("#26333B") pos (72,121) xysize (770,359)
    add Solid("#101A20") pos (73,122) xysize (768,357)
    if iwt_part1_study_visible(study_mode,study_traces,study_target):
        add Transform(Transform(IwtPart1StageFx(study_mode,study_strength,636,trace_targets=study_traces,target=study_target,preview=True,study_motion=study_motion), alpha=(1.0 if study_contrast else iwt_part1_stage_fx_alpha(study_mode,study_strength))), xysize=(768,357),fit="contain") id "p1_vfx_preview" pos (73,122)
    elif study_mode=="trace_echo":
        text "未選樣本留痕：不顯示任何記號" pos (220,275) font lamp_font size 23 color "#A9B2B9"
    if study_mode=="nora_reverse":
        text ("受影響樣本  " + iwt_part1_fx_actor_codes[study_target][1]) pos (88,430) font lamp_font size 18 color "#EDF1F3"
    text ("樣本強度 %.2f" % study_strength) pos (72,490) font lamp_font size 19 color "#A9B2B9"
    text ("高對比只展示原幾何，不代表正式透明度。" if study_contrast else "目前顯示正式樣本透明度。") pos (72,519) font lamp_font size 17 color "#A9B2B9"
    textbutton ("正式透明度" if study_contrast else "高對比檢視") id "p1_vfx_contrast" style "iwt_small" xsize 178 pos (470,486) action ToggleScreenVariable("study_contrast")
    textbutton ("動態試看" if not study_motion else "靜態試看") id "p1_vfx_motion" style "iwt_small" xsize 178 pos (660,486) action ToggleScreenVariable("study_motion")
    grid 2 6:
        pos (863,122)
        spacing 8
        for mode,name,strength in iwt_part1_study_modes:
            textbutton name id ("p1_vfx_mode_"+mode) style "iwt_small" xsize 164 selected (study_mode==mode) action [SetScreenVariable("study_mode",mode),SetScreenVariable("study_strength",strength)]
    if study_mode in ("trace_echo","nora_reverse"):
        text ("勾選樣本留痕" if study_mode=="trace_echo" else "選擇受影響樣本") pos (72,548) font lamp_font size 20 color "#A9B2B9"
        hbox:
            pos (72,580)
            spacing 10
            for actor in ("vera","mila","laurent","gideon","aurelia"):
                textbutton iwt_part1_fx_actor_codes[actor][0] id ("p1_vfx_actor_"+actor) style "iwt_small" xsize 168 selected (actor in study_traces if study_mode=="trace_echo" else actor==study_target) action (SetScreenVariable("study_traces",iwt_part1_study_toggle(study_traces,actor)) if study_mode=="trace_echo" else SetScreenVariable("study_target",actor))
    text "雪為季節示範，第一部秋季原稿不新增雪景。" pos (72,660) font lamp_font size 17 color "#A9B2B9"
    textbutton "返回試演目錄" id "p1_vfx_study_back" style "iwt_small" xsize 230 pos (978,650) action ShowMenu("iwt_studies")
    key "game_menu" action ShowMenu("iwt_studies")
