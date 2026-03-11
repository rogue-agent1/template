#!/usr/bin/env python3
"""template - Simple template engine. Zero deps."""
import sys,re,json,os
def render(tpl,ctx):
    def replace(m):
        key=m.group(1).strip()
        val=ctx
        for k in key.split('.'):val=val[k] if isinstance(val,dict) else val
        return str(val)
    return re.sub(r'\{\{\s*([^}]+?)\s*\}\}',replace,tpl)
def main():
    if len(sys.argv)<2:print('Usage: template.py <template_file> [--vars key=val,...] [--json file]');sys.exit(1)
    tpl=open(sys.argv[1]).read();ctx=dict(os.environ)
    if '--json' in sys.argv:ctx.update(json.load(open(sys.argv[sys.argv.index('--json')+1])))
    if '--vars' in sys.argv:
        for pair in sys.argv[sys.argv.index('--vars')+1].split(','):
            k,v=pair.split('=',1);ctx[k]=v
    print(render(tpl,ctx))
if __name__=='__main__':main()
