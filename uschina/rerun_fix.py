# rerun only the weights-at-pause rows and splice them into the result files
import json, subprocess, os, sys
import scenarios
rows = [k for k in scenarios.SCEN if 'weights stolen at pause start' in k]
for w in ['central', 'slow']:
    for tag, sel in [('', [k for k in rows if not k.startswith('[off]')]), ('off', [k for k in rows if k.startswith('[off]')])]:
        env = dict(os.environ, TAG='fix')
        subprocess.run([sys.executable, 'scenarios.py', w, '40', *sel], env=env, check=True, capture_output=True)
        new = json.load(open(f'results_{w}_fix.json'))
        fn = f"results_{w}{'_' + tag if tag else ''}.json"
        old = [r for r in json.load(open(fn)) if r['name'] not in sel]
        json.dump(old + new, open(fn, 'w')); print(w, tag, len(new))
os.remove('results_central_fix.json') if os.path.exists('results_central_fix.json') else None
