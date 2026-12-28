"""Creates an iPhone simulator on the newest installed iOS 27 runtime and prints its id (some runtimes fit only certain iPhones)."""
import json, subprocess, sys
def sc(*a): return subprocess.run(['xcrun', 'simctl', *a], capture_output=True, text=True)
want = sys.argv[1:] or ['Pro Max', 'Pro', '']
types = json.loads(sc('list', 'devicetypes', '-j').stdout)['devicetypes']
rts = [r for r in json.loads(sc('list', 'runtimes', '-j').stdout)['runtimes'] if r.get('isAvailable') and 'SimRuntime.iOS-27' in r['identifier']]
rts.sort(key=lambda r: ([int(x) for x in r['version'].split('.')], -len(r['identifier'])), reverse=True)
for r in rts:
    sup = [d for d in (r.get('supportedDeviceTypes') or types) if 'iPhone' in d['name']][::-1]
    for w in want:
        for d in sup:
            if w and not d['name'].endswith(w): continue
            c = sc('create', 'shots', d['identifier'], r['identifier'])
            if c.returncode == 0:
                print(d['name'], r['version'], r['identifier'], file=sys.stderr); print(c.stdout.strip()); sys.exit(0)
sys.exit('no iPhone simulator with iOS 27: ' + str([(r['identifier'], len(r.get('supportedDeviceTypes') or [])) for r in rts]))
