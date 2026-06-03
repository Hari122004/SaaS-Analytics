import plotly.express as px
import plotly.graph_objects as go


def render_metric_cards(cards: list[dict], columns: int = 4):
    fig = go.Figure()
    rows = (len(cards) + columns - 1) // columns
    fig.update_layout(
        template="plotly_dark",
        margin=dict(l=0, r=0, t=0, b=0),
        grid=dict(rows=rows, columns=columns),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def line_series(df, x_key: str, y_key: str, title: str):
    if df.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)
    fig = px.line(df, x=x_key, y=y_key, title=title, markers=True)
    fig.update_layout(template="plotly_dark", margin=dict(l=20, r=20, t=40, b=20))
    return fig


def bar_series(df, x_key: str, y_key: str, title: str):
    if df.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)
    fig = px.bar(df, x=x_key, y=y_key, color=y_key, title=title)
    fig.update_traces(marker_line_width=0)
    fig.update_layout(template="plotly_dark", margin=dict(l=20, r=20, t=40, b=20))
    return fig


def donut_pie(df, names_key: str, values_key: str, title: str):
    if df.empty:
        return go.Figure().add_annotation(text="No data available", x=0.5, y=0.5, showarrow=False)
    fig = px.pie(df, names=names_key, values=values_key, hole=0.55, title=title)
    fig.update_layout(template="plotly_dark", margin=dict(l=20, r=20, t=40, b=20))
    return fig


def forecast_line(df, x_key: str, y_key: str, forecast_column: str, title: str):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df[x_key], y=df[y_key], mode="lines+markers", name="Actual"))
    fig.add_trace(go.Scatter(x=df[x_key], y=df[forecast_column], mode="lines+markers", name="Forecast"))
    fig.update_layout(template="plotly_dark", title=title, margin=dict(l=20, r=20, t=40, b=20))
    return fig
