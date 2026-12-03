"""Extract the actual plot function and its transitive definitions for download."""

import ast
from functools import lru_cache
from pathlib import Path


MODULES = {
    path.stem: path
    for path in Path(__file__).resolve().parent.glob("*.py")
}


@lru_cache
def module_definitions(name):
    source = MODULES[name].read_text(encoding="utf-8")
    definitions = {}
    for node in ast.parse(source, filename=name).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            definitions[node.name] = (node, ast.get_source_segment(source, node))
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    definitions[target.id] = (node, ast.get_source_segment(source, node))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                local = alias.asname or alias.name.split(".")[0]
                definitions[local] = (node, alias)
    return definitions


def standalone_source(slug, specification):
    draw, *args = specification
    imports = {}
    constants = {}
    functions = {}
    included = set()

    def include(module, name):
        key = (module, name)
        if key in included:
            return
        included.add(key)
        definition = module_definitions(module).get(name)
        if definition is None:
            return
        node, body = definition
        if isinstance(node, ast.ImportFrom) and node.module in MODULES:
            if body.asname:
                raise ValueError(f"Standalone alias of a project import: {module}.{name}")
            include(node.module, body.name)
        elif isinstance(node, ast.Import):
            imports[ast.unparse(ast.Import(names=[body]))] = None
        elif isinstance(node, ast.ImportFrom):
            imports[ast.unparse(ast.ImportFrom(module=node.module, names=[body], level=node.level))] = None
        else:
            if name in {"ROOT", "SELECTED_EXAMPLE"} and module == "chart_base":
                return
            for child in ast.walk(node):
                if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                    include(module, child.id)
            collection = functions if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else constants
            if name in collection and collection[name] != body:
                raise ValueError(f"Conflicting standalone definition: {slug}.{name}")
            collection[name] = body

    include("chart_base", "configure_plotting")
    include(draw.__module__, draw.__name__)
    call = f"{draw.__name__}({', '.join(map(repr, args))})"
    header = f'''"""Reproduce the {slug} example from the Data Chart Guide.

The seeded observations or model fit are reconstructed here. Running the script
writes its PNG and CSV, and alternate views where applicable. The guide's CSV
contains that same example's inputs or plotted statistics.

Use --font with a Chinese font file if your system has no supported installed
Chinese font. Dependencies are listed in the guide's requirements.txt.
"""

import argparse
from pathlib import Path as FilePath

import matplotlib
matplotlib.use("Agg")
{chr(10).join(sorted(imports))}

ROOT = FilePath("chart-output")
SELECTED_EXAMPLE = {slug!r}
'''
    entry = f'''def main():
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", help="Path to a Chinese font file")
    parser.add_argument("--output", type=FilePath, default=ROOT, help="Output directory")
    options = parser.parse_args()
    ROOT = options.output
    configure_plotting(options.font)
    for folder in ("charts", "data"):
        (ROOT / "assets" / folder).mkdir(parents=True, exist_ok=True)
    {call}


if __name__ == "__main__":
    main()
'''
    code = "\n\n\n".join([header.rstrip(), *constants.values(), *functions.values(), entry.rstrip()]) + "\n"
    compile(code, slug + ".py", "exec")
    return code


def write_examples(folder, specifications):
    for slug, specification in specifications.items():
        (folder / f"{slug}.py").write_text(standalone_source(slug, specification), encoding="utf-8", newline="\n")
