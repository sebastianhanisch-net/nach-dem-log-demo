"""Das eine Bild: gap über die Online-Schritte, je Startwert eine Linie."""

import plotly.graph_objects as go

import ndl_constants as C


def bild(fall):
    fig = go.Figure()
    for i in C.GEZEICHNET:
        fig.add_trace(go.Scatter(
            x=fall.punkte, y=fall.kurven[i], mode="lines", name=C.LINIE_NAME[i],
            line=dict(color=C.LINIE_FARBE[i], dash=C.LINIE_STRICH[i], width=2.5),
            hovertemplate="Schritt %{x}: gap %{y:.3f}<extra>" + C.LINIE_NAME[i] + "</extra>",
        ))
    oben = max(1.2, float(fall.kurven[list(C.GEZEICHNET)].max()) * 1.05)
    fig.add_hline(y=1.0, line=dict(color="rgba(128,128,128,0.6)", dash="dot"), annotation_text="wie zufällig fahren", annotation_position="top right")
    fig.update_layout(
        height=440, margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0),
        xaxis=dict(title="eigene Schritte nach dem Log", fixedrange=True, range=[0, int(fall.punkte[-1])]),
        yaxis=dict(title="gap (0 = optimal)", fixedrange=True, range=[-0.03, oben]),
    )
    return fig
