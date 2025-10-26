import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import os

# Define the directory path for Edu files
edu_dir = "data/Edu"

def load_data_from_directory(directory):
    dataframes = []
    # Sort the files based on the year extracted from the filename
    sorted_files = sorted(os.listdir(directory), key=lambda x: int(x.split("_")[-1].split("-")[1][:4]))
    for filename in sorted_files:
        if filename.endswith(".xlsx"):
            df = pd.read_excel(os.path.join(directory, filename), header=None)
            # Extract year from filename
            year = filename.split("_")[-1].split("-")[1][:4]
            df.columns = ["State"] + list(df.columns[1:])
            df["Year"] = year
            # Ignore the last row which is the summary row
            df = df.iloc[:-1, :]
            # Use the column 'Egresados Total' directly
            df = df[["State", df.columns[-2], "Year"]]
            df.rename(columns={df.columns[1]: "Egresados Total"}, inplace=True)
            if "Stem" in filename:
                df["Category"] = "STEM Graduates"
            else:
                df["Category"] = "Engineering Graduates"
            dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)

# Load data for Edu files
df_combined = load_data_from_directory(edu_dir)

# Ensure the 'Year' column is a categorical type with the correct order
df_combined["Year"] = pd.Categorical(
    df_combined["Year"],
    categories=[str(year) for year in range(2017, 2024)],  # Adjust the range as needed
    ordered=True,
)

# Summarize data for bar chart
df_bar_chart = df_combined.groupby(["State", "Category", "Year"], as_index=False)[
    "Egresados Total"
].sum()

# Dash application
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

app.layout = dbc.Container(
    [
        html.H2("Labor and Talent Analysis", className="text-center mb-4"),
        dbc.Row(
            [
                dbc.Col(
                    [
                        dcc.RadioItems(
                            id="category-radio",
                            options=[
                                {
                                    "label": "Engineering Graduates",
                                    "value": "Engineering Graduates",
                                },
                                {"label": "STEM Graduates", "value": "STEM Graduates"},
                            ],
                            value="Engineering Graduates",
                            labelStyle={"display": "block"},
                        ),
                        html.Div(id="selected-category", className="text-white mt-2"),
                    ],
                    width=4,
                ),
            ],
            className="mt-3 mb-3",
        ),
        dbc.Tabs(
            [
                dbc.Tab(
                    label="Line Chart",
                    tab_id="line-tab",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col([dcc.Graph(id="line-chart")], width=12),
                            ]
                        )
                    ],
                ),
                dbc.Tab(
                    label="Bar Chart",
                    tab_id="bar-tab",
                    children=[
                        dbc.Row(
                            [
                                dbc.Col(
                                    [
                                        html.Label("Select a Year", className="text-white"),
                                        dcc.Dropdown(
                                            id="year-dropdown",
                                            options=[
                                                {"label": year, "value": year}
                                                for year in df_combined["Year"].unique()
                                            ],
                                            value=df_combined["Year"].unique()[0],
                                            className="mb-4",
                                            style={"backgroundColor": "#333", "color": "#fff"},
                                        ),
                                        html.Div(id="selected-year", className="text-white mt-2"),
                                        dcc.Graph(id="bar-chart")
                                    ],
                                    width=12
                                ),
                            ]
                        )
                    ],
                ),
            ],
            id="tabs",
            active_tab="line-tab",
        ),
        html.Footer(
            [
                html.Div(
                    "© 2024 Your Company. All rights reserved.",
                    className="text-center mt-4",
                ),
            ],
            className="footer bg-dark text-white",
        ),
    ],
    fluid=True,
    className="bg-dark text-white",
)

@app.callback(
    [
        Output("bar-chart", "figure"),
        Output("line-chart", "figure"),
        Output("selected-category", "children"),
    ],
    [
        Input("category-radio", "value"),
        Input("year-dropdown", "value"),
    ],
)
def update_visuals(category, selected_year):
    filtered_df = df_combined[df_combined["Category"] == category]
    filtered_df_bar = filtered_df[filtered_df["Year"] == selected_year]

    bar_chart = px.bar(
        filtered_df_bar,
        x="State",
        y="Egresados Total",
        title=f"{category} by State in {selected_year}",
        template="plotly_dark",
    )

    line_chart = px.line(
        filtered_df,
        x="Year",
        y="Egresados Total",
        color="State",
        title=f"{category} over Years",
        template="plotly_dark",
    )
    
    line_chart.update_xaxes(type='category')

    selected_category_text = f"Selected Category: {category}"

    return bar_chart, line_chart, selected_category_text

if __name__ == "__main__":
    app.run_server(debug=True)
