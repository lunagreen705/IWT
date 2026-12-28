# Copied to a disposable private profiling project only, never a release script.
init python:
    import time as iwt_profile_time
    import json as iwt_profile_json
    import os as iwt_profile_os
    import sys as iwt_profile_sys
    import statistics as iwt_profile_stats
    iwt_profile_times = []

    class IwtProfileProbe(renpy.Displayable):
        def render(self,width,height,st,at):
            iwt_profile_times.append(iwt_profile_time.perf_counter())
            renpy.redraw(self,0)
            return renpy.Render(1,1)

    def iwt_profile_peak_kib():
        try:
            if iwt_profile_sys.platform.startswith("linux"):
                import resource
                return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if iwt_profile_sys.platform=="win32":
                import ctypes
                from ctypes import wintypes
                class Counters(ctypes.Structure):
                    _fields_=[("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)] + [(name,ctypes.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]
                counters=Counters();counters.cb=ctypes.sizeof(counters)
                get_process=ctypes.windll.kernel32.GetCurrentProcess
                get_process.restype=wintypes.HANDLE
                get_memory=ctypes.windll.psapi.GetProcessMemoryInfo
                get_memory.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
                get_memory.restype=wintypes.BOOL
                if get_memory(get_process(),ctypes.byref(counters),counters.cb):
                    return counters.PeakWorkingSetSize/1024.0
        except Exception:
            pass
        return None

    def iwt_profile_phase(seconds):
        iwt_profile_times[:]=[]
        renpy.pause(seconds,hard=True)
        if len(iwt_profile_times)<2:
            raise Exception("Not enough native render callbacks for a measurement")
        gaps=[(b-a)*1000 for a,b in zip(iwt_profile_times,iwt_profile_times[1:])]
        sorted_gaps=sorted(gaps)
        elapsed=iwt_profile_times[-1]-iwt_profile_times[0]
        return {"callbacks":len(iwt_profile_times),"observed_seconds":round(elapsed,3),"render_callbacks_per_second":round((len(iwt_profile_times)-1)/elapsed,2),"median_interval_ms":round(iwt_profile_stats.median(gaps),2),"p95_interval_ms":round(sorted_gaps[min(len(sorted_gaps)-1,int(len(sorted_gaps)*.95))],2),"process_peak_rss_kib":iwt_profile_peak_kib()}

screen iwt_profile_monitor():
    zorder 310
    add IwtProfileProbe()

label splashscreen:
    $ preferences.text_cps = 0
    $ renpy.set_physical_size((1280,720))
    $ persistent.iwt_directed_reduced = False
    $ persistent.iwt_directed_performance = False
    $ iwt_logic_traces = ("vera","mila","laurent","gideon","aurelia")
    $ iwt_directed_reset()
    $ iwt_directed_enter("benchmark",0)
    $ renpy.show_screen("iwt_directed_say",who="TECHNICAL",what="Private benchmark: six approved base sprites. Not an author scene.",actor_key="nora")
    $ renpy.show_screen("iwt_profile_monitor")
    $ renpy.pause(0.8,hard=True)
    $ active_metrics = iwt_profile_phase(2.0)
    $ persistent.iwt_directed_reduced = True
    $ iwt_directed_draw()
    $ iwt_directed_draw_fx()
    $ iwt_directed_draw_glass()
    $ renpy.pause(0.4,hard=True)
    $ reduced_metrics = iwt_profile_phase(2.0)
    $ persistent.iwt_directed_reduced = False
    $ persistent.iwt_directed_performance = True
    $ iwt_directed_refresh_quality()
    $ renpy.pause(0.4,hard=True)
    $ performance_metrics = iwt_profile_phase(2.0)
    python:
        renderer=renpy.get_renderer_info()
        metrics={"renderer":{k:str(renderer[k]) for k in ("renderer","gpu_vendor","gpu_name","gpu_driver") if k in renderer},"physical_size":list(renpy.get_physical_size()),"virtual_size":[config.screen_width,config.screen_height],"active":active_metrics,"reduced":reduced_metrics,"performance":performance_metrics}
        with open(iwt_profile_os.path.join(config.basedir,"native-profile.json"),"w",encoding="utf8") as stream:
            iwt_profile_json.dump(metrics,stream,indent=2)
    $ renpy.quit(status=0)
    return
