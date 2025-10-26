import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import numpy as np
import json
import plotly.express as px
import dash_leaflet as dl

# Load GeoJSON file for Mexican states
with open("mx_geojson_updated.json") as f:
    geojson = json.load(f)

# Define states and their approximate central coordinates
states = [
    {"name": "Aguascalientes", "code": "AG", "lat": 21.8853, "lon": -102.2916},
    {"name": "Baja California", "code": "BC", "lat": 30.8406, "lon": -115.2838},
    {"name": "Baja California Sur", "code": "BS", "lat": 26.0444, "lon": -111.6661},
    {"name": "Campeche", "code": "CM", "lat": 19.8301, "lon": -90.5349},
    {"name": "Chiapas", "code": "CS", "lat": 16.7569, "lon": -93.1292},
    {"name": "Chihuahua", "code": "CH", "lat": 28.6330, "lon": -106.0691},
    {"name": "Coahuila", "code": "CO", "lat": 27.0587, "lon": -101.7068},
    {"name": "Colima", "code": "CL", "lat": 19.1223, "lon": -104.0072},
    {"name": "Durango", "code": "DG", "lat": 24.5593, "lon": -104.6576},
    {"name": "Guanajuato", "code": "GT", "lat": 21.0190, "lon": -101.2574},
    {"name": "Guerrero", "code": "GR", "lat": 17.4392, "lon": -99.5451},
    {"name": "Hidalgo", "code": "HG", "lat": 20.0911, "lon": -98.7624},
    {"name": "Jalisco", "code": "JA", "lat": 20.6597, "lon": -103.3496},
    {"name": "Mexico City", "code": "CX", "lat": 19.4326, "lon": -99.1332},
    {"name": "Mexico State", "code": "MX", "lat": 19.4969, "lon": -99.7233},
    {"name": "Michoacán", "code": "MI", "lat": 19.5665, "lon": -101.7068},
    {"name": "Morelos", "code": "MO", "lat": 18.6813, "lon": -99.1013},
    {"name": "Nayarit", "code": "NA", "lat": 21.7514, "lon": -104.8455},
    {"name": "Nuevo León", "code": "NL", "lat": 25.6866, "lon": -100.3161},
    {"name": "Oaxaca", "code": "OA", "lat": 17.0732, "lon": -96.7266},
    {"name": "Puebla", "code": "PU", "lat": 19.0413, "lon": -98.2062},
    {"name": "Querétaro", "code": "QT", "lat": 20.5888, "lon": -100.3899},
    {"name": "Quintana Roo", "code": "QR", "lat": 19.1817, "lon": -88.4791},
    {"name": "San Luis Potosí", "code": "SL", "lat": 22.1565, "lon": -100.9855},
    {"name": "Sinaloa", "code": "SI", "lat": 24.8091, "lon": -107.3940},
    {"name": "Sonora", "code": "SO", "lat": 29.0729, "lon": -110.9559},
    {"name": "Tabasco", "code": "TB", "lat": 17.8409, "lon": -92.6189},
    {"name": "Tamaulipas", "code": "TM", "lat": 23.7417, "lon": -99.1456},
    {"name": "Tlaxcala", "code": "TL", "lat": 19.3139, "lon": -98.2400},
    {"name": "Veracruz", "code": "VE", "lat": 19.1738, "lon": -96.1342},
    {"name": "Yucatán", "code": "YU", "lat": 20.7099, "lon": -89.0943},
    {"name": "Zacatecas", "code": "ZA", "lat": 22.7709, "lon": -102.5832},
]

num_states = len(states)

# Synthetic data for treemap
categories = [
    'Bureaucracy', 'Input/Costs', 'Labor and Life Quality', 'Logistics & Infrastructure', 'Macroconomic'
]
subcategories = {
    'Bureaucracy': ['Electronic Government', 'Compliance with local and international regulations'],
    'Input/Costs': ['Raw Material and Mining', 'Electricity Prices', 'Water Prices', 'Power and water supply', 'Industrial real estate'],
    'Labor and Life Quality': ['Criminal Incidents', 'Labor Strikes', 'Housing', 'Social Security Enrollment', 
                               'Transfer Time Home to Work', 'Availability of skilled labor and training institutions', 
                               'Crime rates and safety statistics', 'Educational institutions and workforce training'],
    'Logistics & Infrastructure': ['Location and Logistics', 'Supply Chain Integration', 'Road Infrastructure Map', 
                                   'Logistic Performance', 'Telecommunications', 'Distance between cities', 
                                   'Transportation maps for each city', 'Logistics centers and distribution hubs', 
                                   'Proximity to major highways, ports, and airports', 'Transportation logistics', 
                                   'Railways', 'Roads, utilities, and industrial parks'],
    'Macroconomic': ['FDI', 'Economic & Industrial Complexity', 'Innovation', 'Innovation and economic activity', 
                     'GDP, Employment rates']
}

data = {
    "State": [state["name"] for state in states],
    "Code": [state["code"] for state in states],
    "Labor Availability": np.random.randint(50, 100, num_states),
    "Tax Incentives": np.random.randint(10, 50, num_states),
    "Electricity Costs": np.random.randint(5, 15, num_states),
    "Transport Connectivity": np.random.randint(50, 100, num_states),
    "Water Availability": np.random.randint(50, 100, num_states),
    "Environmental Risks": np.random.randint(5, 50, num_states),
}

# Add treemap indicators to the main dataframe
for category in subcategories:
    for subcategory in subcategories[category]:
        data[subcategory] = np.random.randint(1, 100, num_states)

df = pd.DataFrame(data)

treemap_data = {'Category': [], 'Indicator': [], 'Value': []}
for cat in categories:
    for subcat in subcategories[cat]:
        treemap_data['Category'].append(cat)
        treemap_data['Indicator'].append(subcat)
        treemap_data['Value'].append(np.random.randint(1, 100))

df_treemap = pd.DataFrame(treemap_data)

# Define colors for categories
category_colors = {
    'Bureaucracy': 'rgba(255, 127, 80, 0.6)',  # Coral
    'Input/Costs': 'rgba(135, 206, 235, 0.6)',  # SkyBlue
    'Labor and Life Quality': 'rgba(144, 238, 144, 0.6)',  # LightGreen
    'Logistics & Infrastructure': 'rgba(255, 215, 0, 0.6)',  # Gold
    'Macroconomic': 'rgba(216, 191, 216, 0.6)'  # Thistle
}

# Create the treemap figure
fig_treemap = px.treemap(df_treemap, path=['Category', 'Indicator'], values='Value', title='Site Selection Criteria Visualization', color='Category', color_discrete_map=category_colors)
fig_treemap.update_layout(margin=dict(t=50, l=25, r=25, b=25))

# Initialize the Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# Define the layout
app.layout = dbc.Container([
    html.H1("State-Level Data Visualization in Mexico", className='text-center mb-4'),
    dbc.Row([
        dbc.Col([
            dcc.Dropdown(
                id='state-dropdown',
                options=[{'label': state, 'value': state} for state in df['State'].unique()],
                placeholder="Select a state"
            )
        ], width=6),
        dbc.Col([
            dcc.Dropdown(
                id='category-dropdown',
                options=[
                    {'label': 'Labor Availability', 'value': 'Labor Availability'},
                    {'label': 'Tax Incentives', 'value': 'Tax Incentives'},
                    {'label': 'Electricity Costs', 'value': 'Electricity Costs'},
                    {'label': 'Transport Connectivity', 'value': 'Transport Connectivity'},
                    {'label': 'Water Availability', 'value': 'Water Availability'},
                    {'label': 'Environmental Risks', 'value': 'Environmental Risks'}
                ],
                placeholder="Select a category for choropleth"
            )
        ], width=6),
    ], className='mt-3 mb-3'),
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='map', style={'width': '100%', 'height': '60vh'}),
        ], width=12),
    ]),
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='treemap', figure=fig_treemap),
        ], width=12),
    ]),
    dbc.Row([
        dbc.Col([
            dcc.Graph(id='chart', figure={}, style={'display': 'none'}),
        ], width=12),
    ]),
    dbc.Row([
        dbc.Col([
            html.Button("Back to Treemap", id='back-button', n_clicks=0, style={'display': 'none'}),
        ], width=12),
    ]),
], fluid=True)

@app.callback(
    Output('chart', 'figure'),
    [Input('treemap', 'clickData')]
)
def display_chart(clickData):
    if clickData:
        indicator = clickData['points'][0]['label']
        filtered_df = df[['State', indicator]].rename(columns={indicator: 'Value'})
        chart = px.bar(filtered_df, x='State', y='Value', title=indicator)
        return chart
    return {}

@app.callback(
    [Output('treemap', 'style'), Output('chart', 'style'), Output('back-button', 'style')],
    [Input('treemap', 'clickData'), Input('back-button', 'n_clicks')]
)
def toggle_view(clickData, n_clicks):
    ctx = dash.callback_context

    if not ctx.triggered:
        return {'display': 'block'}, {'display': 'none'}, {'display': 'none'}

    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]

    if trigger_id == 'treemap' and clickData:
        return {'display': 'none'}, {'display': 'block', 'width': '100%'}, {'display': 'block'}

    if trigger_id == 'back-button' and n_clicks:
        return {'display': 'block'}, {'display': 'none'}, {'display': 'none'}

    return {'display': 'block'}, {'display': 'none'}, {'display': 'none'}

@app.callback(
    Output('map', 'figure'),
    [Input('category-dropdown', 'value'), Input('state-dropdown', 'value')]
)
def update_choropleth(category, selected_state):
    if not category:
        category = 'Labor Availability'
    
    fig = px.choropleth(
        df,
        geojson=geojson,
        locations='State',
        featureidkey="properties.state_name",
        color=category,
        hover_name='State',
        projection="mercator",
        title=f"{category} by State"
    )
    fig.update_geos(fitbounds="locations", visible=False)
    
    if selected_state:
        state_info = next((state for state in states if state['name'] == selected_state), None)
        if state_info:
            fig.update_geos(center={"lat": state_info['lat'], "lon": state_info['lon']}, fitbounds=None, scope="north america")

    return fig

if __name__ == '__main__':
    app.run_server(debug=True)
