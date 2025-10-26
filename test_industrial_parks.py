import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
import geopandas as gpd
import pandas as pd
import folium
from dash.dependencies import Input, Output

# Load the data
state_geo = gpd.read_file('shapes/state_shape/INEGI_Estatal_.shp')
muni_geo = gpd.read_file('shapes/muni_shape/muni_2018gw_standardized.shp')
industrial_parks = pd.read_csv('data/industrial_parks_2024-07-30T10_59_12.764Z.csv')

# Preprocess the data to count the number of parks per municipality
parks_count = industrial_parks.groupby(['State', 'Municipality ID']).size().reset_index(name='Parks')
parks_list = industrial_parks.groupby(['State', 'Municipality ID'])['Industrial Parks'].apply(list).reset_index()

# Merge the two dataframes
merged_parks = pd.merge(parks_count, parks_list, on=['State', 'Municipality ID'])

# Convert CVEGEO to int for consistency in merging
muni_geo['CVEGEO'] = muni_geo['CVEGEO'].astype(int)
merged_parks['Municipality ID'] = merged_parks['Municipality ID'].astype(int)

# Merge with the municipality GeoDataFrame
merged_geo = muni_geo.merge(merged_parks, left_on='CVEGEO', right_on='Municipality ID', how='left')

def create_full_map():
    m = folium.Map(location=[23.6345, -102.5528], zoom_start=5)

    # Add state boundaries
    folium.GeoJson(
        state_geo,
        name='State Boundaries',
        style_function=lambda x: {'fillColor': 'transparent', 'color': 'black', 'weight': 1.5}
    ).add_to(m)

    # Add municipalities with industrial parks data
    choropleth = folium.Choropleth(
        geo_data=merged_geo,
        name='choropleth',
        data=merged_geo,
        columns=['CVEGEO', 'Parks'],
        key_on='feature.properties.CVEGEO',
        fill_color='YlOrRd',
        fill_opacity=0.7,
        line_opacity=0.2,
        nan_fill_color='white',
        legend_name='Number of Industrial Parks'
    ).add_to(m)

    # Add tooltips
    for _, row in merged_geo.iterrows():
        if not pd.isna(row['Parks']):
            tooltip_text = f"State: {row['NOM_ENT']}<br>Municipality: {row['NOM_MUN']}<br>Parks: {row['Parks']}"
            folium.GeoJson(
                row['geometry'],
                style_function=lambda x: {'fillColor': '#ffffff00', 'color': 'black', 'weight': 1.5},
                tooltip=folium.Tooltip(tooltip_text, sticky=True)
            ).add_to(m)

    folium.LayerControl().add_to(m)

    return m._repr_html_()

# Create the Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col(html.H1("Industrial Parks Map", className="text-center"))
    ]),
    # Full Map Section
    dbc.Row([
        dbc.Col(
            dcc.Loading(
                id="loading-folium-map",
                type="default",
                children=[
                    html.Iframe(id='folium-map', srcDoc=create_full_map(), width='100%', height='800')
                ],
                overlay_style={"visibility":"visible", "opacity": .5, "backgroundColor": "white"},
                custom_spinner=html.H2(["Loading Map", dbc.Spinner(color="warning", type="grow")]),
            )
        )
    ]),
    html.Br(),
    # Dropdowns for State and Municipality Selection
    dbc.Row([
        dbc.Col(dcc.Dropdown(
            id='select-state',
            options=[{'label': state, 'value': state} for state in industrial_parks['State'].unique()],
            placeholder="Select State"
        ), width=6),
        dbc.Col(dcc.Dropdown(
            id='select-municipality',
            placeholder="Select Municipality"
        ), width=6)
    ]),
    html.Br(),
    # Display selected parks
    dbc.Row([
        dbc.Col(html.Div(id='parks-list', className="parks-list"))
    ])
])

@app.callback(
    Output('select-municipality', 'options'),
    Input('select-state', 'value')
)
def set_municipality_options(selected_state):
    if selected_state:
        municipalities = industrial_parks[industrial_parks['State'] == selected_state]['Municipality'].unique()
        return [{'label': municipality, 'value': municipality} for municipality in municipalities]
    return []

@app.callback(
    Output('parks-list', 'children'),
    [Input('select-state', 'value'),
     Input('select-municipality', 'value')]
)
def update_parks_list(selected_state, selected_municipality):
    if selected_state:
        if selected_municipality:
            parks = industrial_parks[(industrial_parks['State'] == selected_state) & (industrial_parks['Municipality'] == selected_municipality)]['Industrial Parks'].tolist()
        else:
            parks = industrial_parks[industrial_parks['State'] == selected_state]['Industrial Parks'].tolist()
        
        if parks:
            return dbc.Card([
                dbc.CardHeader(f"Industrial Parks in {selected_state}{' - ' + selected_municipality if selected_municipality else ''}"),
                dbc.CardBody([
                    html.Ul([html.Li(html.A(park, href=f"https://www.google.com/search?q={park}", target="_blank")) for park in parks])
                ])
            ])
        else:
            return dbc.Alert("No industrial parks found in the selected area.", color="warning")
    return []

if __name__ == '__main__':
    app.run_server(debug=True)
