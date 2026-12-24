'''Interactive viewer for the original and cleaned signals.

Run `python dashboard.py` and open http://127.0.0.1:8050
'''
import plotly.graph_objs as go
from dash import Dash, Input, Output, dcc, html

from analysis import clean_all
from parser import ECG, PLETH, SAMPLING_RATE, load_signals


def make_figure(df, cleaned, name, start, seconds):
    window = slice(int(start * SAMPLING_RATE), int((start + seconds) * SAMPLING_RATE))
    time = df.index[window]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=time, y=df[name].iloc[window], mode='lines',
                             name='Original', line=dict(color='#8a8984', width=3)))
    fig.add_trace(go.Scatter(x=time, y=cleaned[name].iloc[window], mode='lines',
                             name='Cleaned', line=dict(color='#257de0', width=1.5)))
    fig.update_layout(title=name, xaxis_title='Time (s)', yaxis_title='Amplitude',
                      template='plotly_white', hovermode='x unified')
    return fig


def create_app(df):
    # Clean once at start-up, not every time a slider moves.
    cleaned = clean_all(df)
    last_start = int(df.index[-1]) - 10

    app = Dash(__name__)
    app.layout = html.Div([
        html.H1('ECG & PLETH Signal Viewer'),
        html.Label('Start (s):'),
        dcc.Slider(id='start-slider', min=0, max=last_start, step=1, value=1500,
                   marks={i: str(i) for i in range(0, last_start, 1000)}),
        html.Label('Window size (s):'),
        dcc.Slider(id='window-slider', min=1, max=10, step=1, value=4),
        dcc.Graph(id='ecg-graph'),
        dcc.Graph(id='pleth-graph'),
    ], style={'fontFamily': 'sans-serif', 'margin': '24px'})

    @app.callback(
        Output('ecg-graph', 'figure'),
        Output('pleth-graph', 'figure'),
        Input('start-slider', 'value'),
        Input('window-slider', 'value'),
    )
    def update_graph(start, seconds):
        return (make_figure(df, cleaned, ECG, start, seconds),
                make_figure(df, cleaned, PLETH, start, seconds))

    return app


if __name__ == '__main__':
    create_app(load_signals()).run()
