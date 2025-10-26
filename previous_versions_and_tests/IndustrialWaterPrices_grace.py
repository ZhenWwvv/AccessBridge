import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import os

# Define the directory path for Water files
water_dir = "data/Water"


def load_water_data(directory):
    dataframes = []
    # Sort the files based on the year extracted from the filename
    sorted_files = sorted(
        os.listdir(directory), key=lambda x: int(x.split("_")[-1].split(".")[0])
    )
    for filename in sorted_files:
        if filename.endswith(".csv"):
            df = pd.read_csv(os.path.join(directory, filename))
            # Extract year from filename
            year = filename.split("_")[-1].split(".")[0]
            df["Year"] = year
            dataframes.append(df)
    return pd.concat(dataframes, ignore_index=True)


# Load data for Water files
df_combined = load_water_data(water_dir)

# Ensure the 'Year' column is a categorical type with the correct order
df_combined["Year"] = pd.Categorical(
    df_combined["Year"],
    categories=sorted(df_combined["Year"].unique()),  # Ensure the order is correct
    ordered=True,
)

# Fill missing data for 'usoindustrial' with 'usocomercial' and 'usodomestica'
df_combined["usoindustrial"] = (
    df_combined["usoindustrial"]
    .fillna(df_combined["usocomercial"])
    .fillna(df_combined["usodomestica"])
)

# Only keep necessary columns
df_combined = df_combined[["ciudad", "Year", "usoindustrial"]]

# Dash application
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])

app.layout = dbc.Container(
    [
        html.H2("Water Usage Analysis", className="text-center mb-4"),
        dbc.Row(
            [
                dbc.Col(
                    [
                        html.Button(
                            "Update Chart",
                            id="update-button",
                            className="btn btn-primary",
                        ),
                        dcc.Graph(id="line-chart"),
                    ],
                    width=12,
                ),
            ]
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


@app.callback(Output("line-chart", "figure"), [Input("update-button", "n_clicks")])
def update_visuals(n_clicks):
    line_chart = px.line(
        df_combined,
        x="Year",
        y="usoindustrial",
        color="ciudad",
        title="Industrial Water Usage over Years by City",
        template="plotly_dark",
        width=1600,  # Set the width to make the chart wider
    )

    line_chart.update_xaxes(type="category")

    return line_chart


if __name__ == "__main__":
    app.run_server(debug=True)
