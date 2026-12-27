import time,threading,psutil

def measure(fn):
    p=psutil.Process();stop=threading.Event();rss=[p.memory_info().rss]
    def sample():
        while not stop.wait(.005):rss.append(p.memory_info().rss)
    t=threading.Thread(target=sample,daemon=True);t.start();c0=time.process_time_ns();start=time.perf_counter()
    try:result=fn()
    finally:
        wall=time.perf_counter()-start;seconds=(time.process_time_ns()-c0)/1e9;rss.append(p.memory_info().rss);stop.set();t.join()
    return result,dict(wall_s=wall,cpu_s=seconds,cpu_pct_one_core=100*seconds/wall,rss_peak_mib=max(rss)/2**20,rss_start_mib=rss[0]/2**20,rss_delta_mib=(max(rss)-rss[0])/2**20)
