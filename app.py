import pandas as pd
import random
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from dash import Dash, dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
from wordcloud import WordCloud
import base64

# 🧠 Sentiment Analyzer
analyzer = SentimentIntensityAnalyzer()

# 🌍 Sample Data (simulate live)
sample_texts = [
    ("I love AI and future tech!", "USA"),
    ("This economy is terrible", "India"),
    ("Amazing weather today", "UK"),
    ("I am stressed about exams", "India"),
    ("Life is beautiful", "Canada"),
    ("Traffic is horrible", "India"),
    ("Feeling excited about new opportunities", "USA"),
    ("This is frustrating and annoying", "UK"),
]

# 🔄 Generate live data
def generate_data(n=25):
    data = random.choices(sample_texts, k=n)
    df = pd.DataFrame(data, columns=["text", "location"])
    return df

# 🧠 Sentiment function
def get_sentiment(text):
    score = analyzer.polarity_scores(text)["compound"]
    if score >= 0.05:
        return "Positive"
    elif score <= -0.05:
        return "Negative"
    else:
        return "Neutral"

# 🤖 Insight generator
def generate_insight(df):
    counts = df["sentiment"].value_counts()
    pos = counts.get("Positive", 0)
    neg = counts.get("Negative", 0)

    if pos > neg:
        return "🟢 Internet mood is mostly POSITIVE"
    elif neg > pos:
        return "🔴 Internet mood is mostly NEGATIVE"
    else:
        return "🟡 Internet mood is MIXED"

# ☁️ WordCloud generator
def generate_wordcloud(df):
    text = " ".join(df["text"])
    wc = WordCloud(width=600, height=300, background_color="black").generate(text)
    wc.to_file("wordcloud.png")
    encoded = base64.b64encode(open("wordcloud.png", "rb").read()).decode()
    return "data:image/png;base64," + encoded

# 🚀 App
app = Dash(__name__)

app.layout = html.Div(
    style={
        "background": "linear-gradient(135deg, #1e1e2f, #111)",
        "color": "white",
        "padding": "20px",
        "fontFamily": "Arial"
    },
    children=[

        html.H1("🌍 Mood of the Internet (Premium Dashboard)",
                style={"textAlign": "center"}),

        html.Div(id="insight-box",
                 style={
                     "textAlign": "center",
                     "fontSize": "22px",
                     "marginBottom": "20px"
                 }),

        html.Div([
            dcc.Graph(id="bar-chart", style={"width": "48%", "display": "inline-block"}),
            dcc.Graph(id="map", style={"width": "48%", "display": "inline-block"}),
        ]),

        html.Div([
            html.H3("🔥 Trending Words"),
            html.Img(id="wordcloud", style={"width": "60%"})
        ], style={"textAlign": "center"}),

        dcc.Interval(id="interval", interval=5000, n_intervals=0)
    ]
)
# 🔄 Update callback
@app.callback(
    [Output("bar-chart", "figure"),
     Output("map", "figure"),
     Output("insight-box", "children"),
     Output("wordcloud", "src")],
    [Input("interval", "n_intervals")]
)
def update(n):
    df = generate_data()
    df["sentiment"] = df["text"].apply(get_sentiment)

    # Bar chart
    counts = df["sentiment"].value_counts()
    fig_bar = px.bar(
        x=counts.index,
        y=counts.values,
        color=counts.index,
        title="📊 Sentiment Distribution"
    )

    # Map
    fig_map = px.scatter_geo(
        df,
        locations="location",
        locationmode="country names",
        color="sentiment",
        title="🌍 Global Mood Map"
    )

    insight = generate_insight(df)
    wordcloud = generate_wordcloud(df)

    return fig_bar, fig_map, insight, wordcloud

if __name__ == "__main__":
    app.run(debug=True)
