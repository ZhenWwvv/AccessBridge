
import pandas as pd
import json
import folium
from branca.element import Template, MacroElement
from jinja2 import Template as JinjaTemplate

#creat_state_map


def rename_columns(finename):
	df = pd.read_excel(finename)
	df.columns = df.columns.str.replace(r'^A\d{3}A\s*', '', regex=True)
	df = df.rename(columns={'Total de ingresos (millones de pesos)': 'Total Sales Value (millions of pesos)', 
		'Producción bruta total (millones de pesos)': 'Total gross production (millions of pesos)', 
		'Valor agregado censal bruto (millones de pesos)': 'Gross census added value (millions of pesos)'})
	# print(df.columns)
	return df


def creat_state_map(finename):
	# geojson file
	with open('mx_states.geojson', 'r', encoding='utf-8') as f:
	    geojson_data = json.load(f)

	# get state_codes
	valid_state_codes = set(feature['properties']['state_code'] for feature in geojson_data['features'])
	excel_file ='data/'+finename+'.xlsx'
	df=rename_columns(excel_file)
	df = df[df['Entidad'].str.len() >= 1]
	df = df[df['Año Censal'] == 2018]
	
	# Clean the data and make sure the first two characters of the "Entidad" field are the state_code in the geojson data.
	df['state_code'] = df['Entidad'].apply(lambda x: x.split()[0].zfill(2))

	# Only keep state_codes that exist in geojson
	df = df[df['state_code'].isin(valid_state_codes)]

	# Define selectable data columns
	data_columns = [
	    'Total Sales Value (millions of pesos)',
	    'Total gross production (millions of pesos)',
	    'Gross census added value (millions of pesos)',
	]

	# Creating the initial map
	m = folium.Map(location=[23.634501, -102.552784], zoom_start=5)

	# Create a custom HTML template that contains the drop-down box and map container
	template = """
	{% macro html(this, kwargs) %}
	<!DOCTYPE html>
	<html>
	<head>
	    <meta charset="utf-8">
	    <meta name="viewport" content="width=device-width, initial-scale=1.0">
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.js"></script>
	    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.css" />
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/chroma-js/2.1.0/chroma.min.js"></script>
	    <style>
	        #map { height: 100vh; width: 100%; }
	        .info {
	            padding: 6px 8px;
	            font: 14px/16px Arial, Helvetica, sans-serif;
	            background: white;
	            background: rgba(255,255,255,0.8);
	            box-shadow: 0 0 15px rgba(0,0,0,0.2);
	            border-radius: 5px;
	        }
	        .info h4 { margin: 0 0 5px; color: #777; }
	        .legend {
	            line-height: 18px;
	            color: #555;
	        }
	        .legend i {
	            width: 18px;
	            height: 18px;
	            float: left;
	            margin-right: 8px;
	            opacity: 0.7;
	        }
	        .custom-tooltip {
	            background-color: white;
	            border: 1px solid #ccc;
	            padding: 5px;
	            font-size: 12px;
	        }
	    </style>
	</head>
	<body>
	    <div style="position: fixed; top: 10px; right: 10px; z-index:9999; font-size:14px;">
	        <select id="data-selector" style="width: 300px;">
	            {% for option in this.data_columns %}
	            <option value="{{ option }}">{{ option }}</option>
	            {% endfor %}
	        </select>
	    </div>
	    <div id="map"></div>
	    <script>
	        var dataColumns = {{ this.data_columns|tojson }};
	        var geojsonData = {{ this.geojson_data|tojson }};
	        var csvData = {{ this.csv_data|tojson }};
	        var map;
	        var currentLayer;
	        var legend;
	        
	        function createMap(selectedColumn) {
	            console.log("Creating map with selected column:", selectedColumn);
	            
	            if (!map) {
	                map = L.map('map').setView([23.634501, -102.552784], 5);
	                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
	                    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
	                }).addTo(map);
	            } else {
	                if (currentLayer) {
	                    map.removeLayer(currentLayer);
	                }
	                if (legend) {
	                    map.removeControl(legend);
	                }
	            }
	            
	            var data = csvData.filter(function(row) {
	                return row[selectedColumn] !== null && row[selectedColumn] !== undefined && !isNaN(row[selectedColumn]);
	            });
	            
	            console.log("Filtered data:", data);
	            
	            var values = data.map(function(row) { return row[selectedColumn]; });
	            var minValue = Math.min.apply(null, values);
	            var maxValue = Math.max.apply(null, values);
	            
	            var colorScale = chroma.scale(['#EDF8FB', '#BFD3E6', '#9EBCDA', '#8C96C6', '#8856A7', '#810F7C'])
	                .domain([minValue, maxValue]);
	            
	            function getColor(value) {
	                return value !== null && !isNaN(value) ? colorScale(value).hex() : '#808080';
	            }
	            
	            function style(feature) {
	                var stateCode = feature.properties.state_code;
	                var stateData = data.find(function(row) {
	                    return row.state_code === stateCode;
	                });
	                var value = stateData ? stateData[selectedColumn] : null;
	                
	                return {
	                    fillColor: getColor(value),
	                    weight: 2,
	                    opacity: 1,
	                    color: 'white',
	                    fillOpacity: 0.7
	                };
	            }
	            
	            currentLayer = L.geoJSON(geojsonData, {
	                style: style,
	                onEachFeature: function(feature, layer) {
	                    var stateCode = feature.properties.state_code;
	                    var stateData = data.find(function(row) {
	                        return row.state_code === stateCode;
	                    });
	                    var value = stateData ? stateData[selectedColumn] : 'No data';
	                    var stateName = stateData ? stateData.Entidad.split(' ').slice(1).join(' ') : feature.properties.state_name;
	                    layer.bindTooltip('State: ' + stateName + '<br>' + selectedColumn + ': ' + value, {
	                        permanent: false,
	                        direction: 'center',
	                        className: 'custom-tooltip'
	                    });
	                }
	            }).addTo(map);
	            
	            // Add legend
	            legend = L.control({position: 'bottomright'});
	            legend.onAdd = function (map) {
	                var div = L.DomUtil.create('div', 'info legend');
	                var grades = chroma.limits(values, 'q', 6);
	                var labels = [];
	                
	                div.innerHTML += '<h4>' + selectedColumn + '</h4>';
	                
	                for (var i = 0; i < grades.length; i++) {
	                    var from = grades[i];
	                    var to = grades[i + 1];
	                    
	                    labels.push(
	                        '<i style="background:' + getColor(from + 0.000001) + '"></i> ' +
	                        from.toFixed(2) + (to ? '&ndash;' + to.toFixed(2) : '+'));
	                }
	                
	                div.innerHTML += labels.join('<br>');
	                return div;
	            };
	            legend.addTo(map);
	        }
	        
	        document.addEventListener('DOMContentLoaded', function() {
	            var dataSelector = document.getElementById('data-selector');
	            createMap(dataSelector.value);
	            
	            dataSelector.addEventListener('change', function() {
	                console.log("Dropdown value changed to:", this.value);
	                createMap(this.value);
	            });
	        });
	    </script>
	</body>
	</html>
	{% endmacro %}
	"""

	# Creating a custom MacroElement
	class MapSelector(MacroElement):
	    def __init__(self, data_columns, geojson_data, csv_data):
	        super(MapSelector, self).__init__()
	        self._template = JinjaTemplate(template)
	        self.data_columns = data_columns
	        self.geojson_data = geojson_data
	        self.csv_data = csv_data.to_dict('records')

	# Add a custom MapSelector to the map
	map_selector = MapSelector(data_columns, geojson_data, df)
	m.get_root().add_child(map_selector)

	# save to HTML file
	m.save('map/2018'+finename+'.html')
	print(f'Save 2018-{finename}.html')

# creat_state_map

creat_state_map("Total SAIC_Exporta_Auto Parts and Accessories")
creat_state_map("Total SAIC_Exporta_Electrical, Electronic Equipment")
creat_state_map("Total SAIC_Exporta_Medical Sciences Appliances")
creat_state_map("Total SAIC_Exporta_Motor Passenger Vehicles")


#creat_municipio_map

import json
import folium
from branca.element import Template, MacroElement
from jinja2 import Template as JinjaTemplate
import pandas as pd
import plotly.graph_objects as go  


def creat_municipio_map(finename):

	with open('merged_geo_test.geojson', 'r', encoding='utf-8') as f:
	    geojson_data = json.load(f)

	valid_state_codes = set(feature['properties']['CVEGEO'] for feature in geojson_data['features'])

	excel_file ='data/'+finename+'.xlsx'
	df=rename_columns(excel_file)
	df = df[df['Municipio'].str.len() >= 1]

	df.columns = df.columns.str.replace(r'^A\d{3}A\s*', '', regex=True)
	df = df.rename(columns={'Total de ingresos (millones de pesos)': 'Total Sales Value (millions of pesos)', 
		'Produccion bruta total (millones de pesos)': 'Total gross production (millions of pesos)', 
		'Valor agregado censal bruto (millones de pesos)': 'Gross census added value (millions of pesos)'})  


	df['CVE_ENT'] = df['Entidad'].apply(lambda x: x.split()[0].zfill(2))
	df['CVE_MUN'] = df['Municipio'].apply(lambda x: x.split()[0].zfill(3)) 
	df['CVEGEO'] = df[['CVE_ENT', 'CVE_MUN']].astype(str).apply(lambda x: ''.join(x), axis=1)  

	df = df[df['CVEGEO'].isin(valid_state_codes)]
	df = df[df['Año Censal'] == 2018]

	# Define selectable data columns
	data_columns = [
	    'Total Sales Value (millions of pesos)',
	    'Total gross production (millions of pesos)',
	    'Gross census added value (millions of pesos)',
	]

	m = folium.Map(location=[23.634501, -102.552784], zoom_start=5)

	template = """
	{% macro html(this, kwargs) %}
	<!DOCTYPE html>
	<html>
	<head>
	    <meta charset="utf-8">
	    <meta name="viewport" content="width=device-width, initial-scale=1.0">
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.js"></script>
	    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.css" />
	    <script src="https://cdnjs.cloudflare.com/ajax/libs/chroma-js/2.1.0/chroma.min.js"></script>
	    <style>
	        #map { height: 100vh; width: 100%; }
	        .info {
	            padding: 6px 8px;
	            font: 14px/16px Arial, Helvetica, sans-serif;
	            background: white;
	            background: rgba(255,255,255,0.8);
	            box-shadow: 0 0 15px rgba(0,0,0,0.2);
	            border-radius: 5px;
	        }
	        .info h4 { margin: 0 0 5px; color: #777; }
	        .legend {
	            line-height: 18px;
	            color: #555;
	        }
	        .legend i {
	            width: 18px;
	            height: 18px;
	            float: left;
	            margin-right: 8px;
	            opacity: 0.7;
	        }
	        .custom-tooltip {
	            background-color: white;
	            border: 1px solid #ccc;
	            padding: 5px;
	            font-size: 12px;
	        }
	    </style>
	</head>
	<body>
	    <div style="position: fixed; top: 10px; right: 10px; z-index:9999; font-size:14px;">
	        <select id="data-selector" style="width: 300px;">
	            {% for option in this.data_columns %}
	            <option value="{{ option }}">{{ option }}</option>
	            {% endfor %}
	        </select>
	    </div>
	    <div id="map"></div>
	    <script>
	        var dataColumns = {{ this.data_columns|tojson }};
	        var geojsonData = {{ this.geojson_data|tojson }};
	        var csvData = {{ this.csv_data|tojson }};
	        var map;
	        var currentLayer;
	        var legend;
	        
	        function createMap(selectedColumn) {
	            console.log("Creating map with selected column:", selectedColumn);
	            
	            if (!map) {
	                map = L.map('map').setView([23.634501, -102.552784], 5);
	                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
	                    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
	                }).addTo(map);
	            } else {
	                if (currentLayer) {
	                    map.removeLayer(currentLayer);
	                }
	                if (legend) {
	                    map.removeControl(legend);
	                }
	            }
	            
	            var data = csvData.filter(function(row) {
	                return row[selectedColumn] !== null && row[selectedColumn] !== undefined && !isNaN(row[selectedColumn]);
	            });
	            
	            console.log("Filtered data:", data);
	            
	            var values = data.map(function(row) { return row[selectedColumn]; });
	            var minValue = Math.min.apply(null, values);
	            var maxValue = Math.max.apply(null, values);
	            
	            var colors = ['#EDF8FB', '#BFD3E6', '#9EBCDA', '#8C96C6', '#8856A7', '#810F7C','#7f007f','#6B006C','#5B005C'];
	            
	            var breaks = chroma.limits(values, 'q', 9);
	            
 	            
	            function getColor(value) {
	                if (value === null || isNaN(value)) return '#808080';
	                for (var i = 0; i < breaks.length; i++) {
	                    if (value <= breaks[i]) return colors[i];
	                }
	                return colors[colors.length - 1];
	            }
	            
	            function style(feature) {
	                var cvegeo = feature.properties.CVEGEO;
	                var municipalityData = data.find(function(row) {
	                    return row.CVEGEO === cvegeo;
	                });
	                var value = municipalityData ? municipalityData[selectedColumn] : null;
	                
	                return {
	                    fillColor: getColor(value),
	                    weight: 2,
	                    opacity: 1,
	                    color: 'white',
	                    fillOpacity: 0.7
	                };
	            }
	            
	            currentLayer = L.geoJSON(geojsonData, {
	                style: style,
	                onEachFeature: function(feature, layer) {
	                    var cvegeo = feature.properties.CVEGEO;
	                    var municipalityData = data.find(function(row) {
	                        return row.CVEGEO === cvegeo;
	                    });
	                    var value = municipalityData ? municipalityData[selectedColumn] : 'No data';
	                    var municipalityName = municipalityData ? municipalityData.Municipio.split(' ').slice(1).join(' ') : feature.properties.NOM_MUN;
	                    var stateName = municipalityData ? municipalityData.Entidad.split(' ').slice(1).join(' ') : feature.properties.NOM_ENT;
	                    layer.bindTooltip('State: ' + stateName + '<br>Municipality: ' + municipalityName + '<br>' + selectedColumn + ': ' + value, {
	                        permanent: false,
	                        direction: 'center',
	                        className: 'custom-tooltip'
	                    });
	                }
	            }).addTo(map);

	            legend = L.control({position: 'bottomright'});
	            legend.onAdd = function (map) {
	                var div = L.DomUtil.create('div', 'info legend');
	                var labels = [];
	                
	                div.innerHTML += '<h4>' + selectedColumn + '</h4>';
	                
	                for (var i = 0; i < breaks.length - 1; i++) {
	                    var from = breaks[i];
	                    var to = breaks[i + 1];
	                    
	                    labels.push(
	                        '<i style="background:' + colors[i] + '"></i> ' +
	                        from.toFixed(2) + (to ? '&ndash;' + to.toFixed(2) : '+'));
	                }
	                
	                div.innerHTML += labels.join('<br>');
	                return div;
	            };
	            legend.addTo(map);
	        }
	        
	        document.addEventListener('DOMContentLoaded', function() {
	            var dataSelector = document.getElementById('data-selector');
	            createMap(dataSelector.value);
	            
	            dataSelector.addEventListener('change', function() {
	                console.log("Dropdown value changed to:", this.value);
	                createMap(this.value);
	            });
	        });
	    </script>
	</body>
	</html>
	{% endmacro %}
	"""

	# Creating a custom MacroElement
	class MapSelector(MacroElement):
	    def __init__(self, data_columns, geojson_data, csv_data):
	        super(MapSelector, self).__init__()
	        self._template = JinjaTemplate(template)
	        self.data_columns = data_columns
	        self.geojson_data = geojson_data
	        self.csv_data = csv_data.to_dict('records')


	map_selector = MapSelector(data_columns, geojson_data, df)
	m.get_root().add_child(map_selector)

	m.save('map/2018'+finename+'.html')
	print(f'Save{2018}-{finename}.html')

# creat map
creat_municipio_map("municipal-SAIC_Exporta_Auto Parts and Accessories")
creat_municipio_map("municipal-SAIC_Exporta_Electrical, Electronic Equipment")
creat_municipio_map("municipal-SAIC_Exporta_Medical Sciences Appliances")
creat_municipio_map("municipal-SAIC_Exporta_Motor Passenger Vehicles")

import pandas as pd
import json
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px

auto_parts = rename_columns('data/Total SAIC_Exporta_Auto Parts and Accessories.xlsx')
electrical = rename_columns('data/Total SAIC_Exporta_Electrical, Electronic Equipment.xlsx')
medical = rename_columns('data/Total SAIC_Exporta_Medical Sciences Appliances.xlsx')
motor = rename_columns('data/Total SAIC_Exporta_Motor Passenger Vehicles.xlsx')


# Data preprocessing
datasets = {
    'Auto Parts': auto_parts,
    'Electrical Equipment': electrical,
    'Medical Appliances': medical,
    'Motor Vehicles': motor
}

for name, df in datasets.items():
    df['Año Censal'] = pd.to_datetime(df['Año Censal'], format='%Y')
    df['Entidad'] = df['Entidad'].str.split().str[1:].str.join(' ')

# Create Dash application
app = dash.Dash(__name__, suppress_callback_exceptions=True)

# Define application layout
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div([
        html.H1("Production Indicators Census", style={'textAlign': 'center', 'color': 'white', 'marginBottom': '50px'}),

        html.Div([
            dcc.Link(
                html.Button('Line Chart', id='line-chart-button', n_clicks=0,
                            style={'fontSize': '16px', 'margin': '10px', 'padding': '10px 20px', 'backgroundColor': '#3498db', 'color': 'white', 'border': 'none', 'borderRadius': '5px', 'cursor': 'pointer'}),
                href='/line-chart'
            ),
            dcc.Link(
                html.Button('Map', id='map-button', n_clicks=0,
                            style={'fontSize': '16px', 'margin': '10px', 'padding': '10px 20px', 'backgroundColor': '#2ecc71', 'color': 'white', 'border': 'none', 'borderRadius': '5px', 'cursor': 'pointer'}),
                href='/map'
            ),


        ], style={'display': 'flex', 'justifyContent': 'center','backgroundColor': '#343a40'}),

    ], style={'backgroundColor': '#343a40', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'}),

    html.Div(id='page-content', style={'margin': '0px', 'padding': '0px', 'backgroundColor': '#343a40', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
])

# Line chart page layout
line_chart_layout = html.Div([
    html.Div([
        html.Div([
            html.Label('Select Dataset:', style={'fontSize': 18, 'color': 'white', 'marginBottom': '10px'}),
            dcc.Dropdown(
                id='dataset-dropdown',
                options=[{'label': k, 'value': k} for k in datasets.keys()],
                value='Auto Parts',
                style={'width': '100%', 'marginBottom': '20px','backgroundColor': '#d0d0d0'}  #下拉框
            )
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.Label('Select Metric:', style={'fontSize': 18, 'color': 'white', 'marginBottom': '10px'}),
            dcc.Dropdown(
                id='metric-dropdown',
                options=[
                    {'label': 'Total Sales Value (millions of pesos)', 'value': 'Total Sales Value (millions of pesos)'},
                    {'label': 'Total gross production (millions of pesos)', 'value': 'Total gross production (millions of pesos)'},
                    {'label': 'Gross census added value (millions of pesos)', 'value': 'Gross census added value (millions of pesos)'}
                ],
                value='Total Sales Value (millions of pesos)',
                style={'width': '100%', 'marginBottom': '20px','backgroundColor': '#d0d0d0'}
            )
        ], style={'width': '48%', 'float': 'right', 'display': 'inline-block','backgroundColor': '#343a40'})
    ]),
    
    dcc.Graph(id='line-chart')
])


# Map page layout
map_layout = html.Div([

    

    html.Iframe(id='map-iframe', srcDoc=open('map/2018municipal-SAIC_Exporta_Auto Parts and Accessories.html', 'r').read(), width='100%', height='600')
])


@app.callback(Output('page-content', 'children'),
              [Input('url', 'pathname')])
def display_page(pathname):
    if pathname == '/line-chart':
        return line_chart_layout
    elif pathname == '/map':
        return map_layout
    else:
        return line_chart_layout  # Default display of line chart

# Line chart callback function
@app.callback(
    Output('line-chart', 'figure'),
    [Input('dataset-dropdown', 'value'),
     Input('metric-dropdown', 'value')]
)


def update_graph(selected_dataset, selected_metric):
    df = datasets[selected_dataset]
    
    df = df[(df['Entidad'] != 'Total Nacional') & (df[selected_metric].notna())]
    
    fig = px.line(df, x='Año Censal', y=selected_metric, color='Entidad',
                  title=f'{selected_dataset}: {selected_metric}',
                  labels={'Año Censal': 'Year', selected_metric: 'Value'})
    
    # Convert plotly.express charts to plotly.graph_objects
    fig = go.Figure(fig.data, fig.layout)  
      
    # Update the x-axis scale 
    fig.update_xaxes(tickvals=[2008, 2013, 2018],  
                     ticktext=['2008', '2013', '2018'],  
                     title_text='Year',  
                     title_font=dict(size=18),  
                     gridcolor='#3C3C3C')  
      
    # Update other layout settings 
    fig.update_layout(  
        plot_bgcolor='black',  
        paper_bgcolor='black',  
        font=dict(family="Arial", size=12, color="white"),  
        title=dict(font=dict(size=24, color="white")),  
        legend=dict(title=dict(text="State")),  
        yaxis=dict(title_font=dict(size=18), gridcolor='#3C3C3C')  
    )  
      
    return fig


app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>Production Indicators Census</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 0;
                background-color:'#343a40';
            }
            .dash-dropdown .Select-control {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
            }
            .dash-dropdown .Select-menu-outer {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
            }
            .dash-graph {
                border-radius: 5px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

if __name__ == '__main__':
    app.run_server(debug=True)


 