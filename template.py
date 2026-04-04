#!/usr/bin/env python3
"""template - Lightweight template engine.

Render templates with variables, loops, conditionals, includes. Zero deps.
"""

import argparse
import json
import os
import re
import sys


def render(text, ctx, base_dir="."):
    # Includes: {% include "file" %}
    def do_include(m):
        path = os.path.join(base_dir, m.group(1).strip('"\''))
        try:
            return open(path).read()
        except OSError:
            return f"[include error: {path}]"
    text = re.sub(r'\{%\s*include\s+(.+?)\s*%\}', do_include, text)

    # For loops: {% for item in items %}...{% endfor %}
    def do_for(m):
        var = m.group(1).strip()
        collection = m.group(2).strip()
        body = m.group(3)
        items = resolve(collection, ctx)
        if not items:
            return ""
        parts = []
        for i, item in enumerate(items):
            local = dict(ctx)
            local[var] = item
            local["loop"] = {"index": i, "index1": i + 1, "first": i == 0, "last": i == len(items) - 1}
            parts.append(render(body, local, base_dir))
        return "".join(parts)
    text = re.sub(r'\{%\s*for\s+(\w+)\s+in\s+(\w[\w.]*)\s*%\}(.*?)\{%\s*endfor\s*%\}', do_for, text, flags=re.DOTALL)

    # Conditionals: {% if expr %}...{% else %}...{% endif %}
    def do_if(m):
        expr = m.group(1).strip()
        true_block = m.group(2)
        else_block = m.group(3) or ""
        negate = False
        if expr.startswith("not "):
            negate = True
            expr = expr[4:].strip()
        val = resolve(expr, ctx)
        truthy = bool(val)
        if negate:
            truthy = not truthy
        return render(true_block if truthy else else_block, ctx, base_dir)
    text = re.sub(r'\{%\s*if\s+(.+?)\s*%\}(.*?)(?:\{%\s*else\s*%\}(.*?))?\{%\s*endif\s*%\}', do_if, text, flags=re.DOTALL)

    # Filters: {{ var | filter }}
    def do_var(m):
        expr = m.group(1).strip()
        parts = expr.split("|")
        val = resolve(parts[0].strip(), ctx)
        for filt in parts[1:]:
            filt = filt.strip()
            if filt == "upper":
                val = str(val).upper()
            elif filt == "lower":
                val = str(val).lower()
            elif filt == "title":
                val = str(val).title()
            elif filt == "strip":
                val = str(val).strip()
            elif filt == "length":
                val = len(val) if hasattr(val, '__len__') else 0
            elif filt == "json":
                val = json.dumps(val)
            elif filt == "default":
                val = val or ""
            elif filt == "reverse":
                val = val[::-1] if isinstance(val, (str, list)) else val
            elif filt.startswith("truncate("):
                n = int(re.search(r'\d+', filt).group())
                val = str(val)[:n] + "..." if len(str(val)) > n else str(val)
        if val is None:
            return ""
        return str(val)
    text = re.sub(r'\{\{\s*(.+?)\s*\}\}', do_var, text)

    return text


def resolve(path, ctx):
    parts = path.strip().split(".")
    val = ctx
    for p in parts:
        if isinstance(val, dict) and p in val:
            val = val[p]
        elif isinstance(val, list) and p.isdigit():
            val = val[int(p)]
        elif hasattr(val, p):
            val = getattr(val, p)
        else:
            return None
    return val


def cmd_render(args):
    tmpl = open(args.template).read()
    if args.data:
        ctx = json.load(open(args.data))
    else:
        ctx = {}
    if args.var:
        for v in args.var:
            k, _, val = v.partition("=")
            ctx[k] = val
    base_dir = os.path.dirname(os.path.abspath(args.template))
    result = render(tmpl, ctx, base_dir)
    if args.output:
        with open(args.output, "w") as f:
            f.write(result)
        print(f"Rendered → {args.output}")
    else:
        print(result)


def cmd_check(args):
    tmpl = open(args.template).read()
    vars_used = set(re.findall(r'\{\{\s*([\w.]+)', tmpl))
    loops = re.findall(r'\{%\s*for\s+\w+\s+in\s+(\w+)', tmpl)
    ifs = re.findall(r'\{%\s*if\s+(.+?)\s*%\}', tmpl)
    includes = re.findall(r'\{%\s*include\s+["\']?(.+?)["\']?\s*%\}', tmpl)

    print(f"  Variables: {', '.join(sorted(vars_used)) or 'none'}")
    print(f"  Loops: {', '.join(loops) or 'none'}")
    print(f"  Conditions: {len(ifs)}")
    print(f"  Includes: {', '.join(includes) or 'none'}")

    # Check balance
    opens = len(re.findall(r'\{%\s*(for|if)\b', tmpl))
    closes = len(re.findall(r'\{%\s*end(for|if)', tmpl))
    if opens != closes:
        print(f"  ⚠ Unbalanced blocks: {opens} opens, {closes} closes")
    else:
        print(f"  ✓ Blocks balanced")


def main():
    p = argparse.ArgumentParser(description="Lightweight template engine")
    sub = p.add_subparsers(dest="cmd")

    rp = sub.add_parser("render", help="Render a template")
    rp.add_argument("template")
    rp.add_argument("-d", "--data", help="JSON data file")
    rp.add_argument("-v", "--var", action="append", help="key=value")
    rp.add_argument("-o", "--output")

    cp = sub.add_parser("check", help="Analyze template")
    cp.add_argument("template")

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        sys.exit(1)
    {"render": cmd_render, "check": cmd_check}[args.cmd](args)


if __name__ == "__main__":
    main()
