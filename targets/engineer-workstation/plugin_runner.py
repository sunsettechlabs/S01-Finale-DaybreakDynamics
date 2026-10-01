#!/usr/bin/env python3
import importlib.util, json, math, sys
spec=importlib.util.spec_from_file_location('active_profile',sys.argv[1])
profile=importlib.util.module_from_spec(spec);spec.loader.exec_module(profile)
temperature=20.0
peak=temperature
for step in range(120):
    cooling=float(profile.cooling_rate(step,temperature))
    if not math.isfinite(cooling): raise ValueError('nonfinite cooling')
    temperature+=2.0-cooling
    if not math.isfinite(temperature): raise ValueError('nonfinite temperature')
    peak=max(peak,temperature)
print(json.dumps({'peak_temperature':round(peak,6),'threshold':80.0,'status':'thermal_failure' if peak>80 else 'passed'}))
