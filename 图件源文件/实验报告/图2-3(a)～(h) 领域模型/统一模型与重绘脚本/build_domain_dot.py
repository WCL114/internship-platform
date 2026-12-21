"""Generate the eight Graphviz DOT sources embedded as figures in the report."""

import html
import json
from pathlib import Path
from unicodedata import east_asian_width

from domain_model import CLASSES, DIAGRAMS

ROOT = Path(__file__).resolve().parent
DOT_DIR = ROOT / 'domain_dot'


def dot_string(value):
    return json.dumps(value, ensure_ascii=False)


def units(value):
    return sum(1 if east_asian_width(c) in 'WF' else 0.61 for c in value)


def node_definition(identifier):
    name, attrs = CLASSES[identifier]
    max_width = int(max([units(name) * 14, *(units(x) * 11 for x in attrs)]) + 18)
    width = max(124, max_width)
    heading = f'<B><FONT POINT-SIZE="14">{html.escape(name)}</FONT></B>'
    attributes = '<BR ALIGN="LEFT"/>'.join(html.escape(value) for value in attrs)
    return (
        f'{identifier} [label=<'
        f'<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" WIDTH="{width}" COLOR="#333943">'
        f'<TR><TD BGCOLOR="#F0F2F5">{heading}</TD></TR><HR/>'
        f'<TR><TD ALIGN="LEFT"><FONT POINT-SIZE="11">{attributes}</FONT></TD></TR>'
        f'</TABLE>>];'
    )


def edge_definition(edge):
    source, left, label, right, target, *options = edge
    width = round(units(label) * 10.5 + 12)
    edge_label = (
        f'<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="1" '
        f'WIDTH="{width}"><TR><TD><FONT POINT-SIZE="10">{html.escape(label)}</FONT>'
        '</TD></TR></TABLE>>'
    )
    attributes = [
        f'xlabel={edge_label}', f'taillabel={dot_string(left)}', f'headlabel={dot_string(right)}',
        'constraint=false',
    ]
    if 'composition' in options:
        attributes.extend(['dir=back', 'arrowtail=diamond', 'arrowsize=0.7'])
    return f'{source} -> {target} [{", ".join(attributes)}];'


def graph_source(figure):
    rows = figure['rows']
    nodes = [item for row in rows for item in row]
    assert len(set(nodes)) == len(nodes)
    output = [
        f'// 图 2-3（{figure["id"]}）{figure["title"]}',
        'digraph Domain {',
        '  graph [charset="UTF-8", rankdir=TB, ranksep="0.75", nodesep="0.63",'
        '         splines=polyline, forcelabels=true, pad="0.22", bgcolor="white", outputorder=edgesfirst, newrank=true];',
        '  node [shape=plain, fontname="Microsoft YaHei", margin=0, fontcolor="#222831"];',
        '  edge [dir=none, fontname="Microsoft YaHei", labelfontname="Microsoft YaHei",'
        '        color="#4D5864", fontcolor="#29313A", labelfontcolor="#131C24",'
        '        labelfontsize=10, labeldistance="1.62", labelangle="32", penwidth="1.0"];',
        '',
    ]
    output.extend('  ' + node_definition(node) for node in nodes)
    output.append('')
    # The invisible guides keep the conceptual views compact on an A4 page.
    for row in rows:
        output.append('  { rank=same; ' + '; '.join(row) + '; }')
        for a, b in zip(row, row[1:]):
            output.append(f'  {a} -> {b} [style=invis, weight=22];')
    for top, bottom in zip(rows, rows[1:]):
        for a, b in zip(top, bottom):
            output.append(f'  {a} -> {b} [style=invis, weight=8];')
    output.append('')
    for edge in figure['edges']:
        assert edge[0] in nodes and edge[4] in nodes
        output.append('  ' + edge_definition(edge))
    return '\n'.join([*output, '}', ''])


def main():
    DOT_DIR.mkdir(exist_ok=True)
    for figure in DIAGRAMS:
        (DOT_DIR / f'2-3{figure["id"]}.dot').write_text(graph_source(figure), encoding='utf-8')


if __name__ == '__main__':
    main()
