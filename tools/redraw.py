import pymupdf
def key(g):
    col=tuple(round(x,2) for x in g['color']) if g.get('color') else None
    fil=tuple(round(x,2) for x in g['fill']) if g.get('fill') else None
    return (g['type'],col,fil,round(g.get('width') or 0,2))
def draw(shape,g,color=None,fill=None,width=None,opacity=1,close=None):
    for it in g['items']:
        t=it[0]
        if t=='l': shape.draw_line(it[1],it[2])
        elif t=='re': shape.draw_rect(it[1])
        elif t=='qu': shape.draw_quad(it[1])
        elif t=='c': shape.draw_bezier(it[1],it[2],it[3],it[4])
    shape.finish(color=color,fill=fill,width=width if width is not None else (g.get('width') or 0.5),
                 closePath=g.get('closePath',False) if close is None else close,even_odd=bool(g.get('even_odd')),
                 lineCap=1,lineJoin=1,stroke_opacity=opacity,fill_opacity=opacity)
