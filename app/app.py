"""Streamlit front-end for the Anime Recommender application.

This file defines a small interactive UI that accepts a user's textual
preferences, passes them to the recommendation pipeline, and displays the
generated natural-language recommendations.

Key pieces:
- `init_pipeline`: lazily initializes and caches the recommendation pipeline
  so it is created once per Streamlit session.
- A simple text input where the user types preferences and the app shows
  recommendations inside a spinner while the model runs.
"""

import streamlit as st
from pipeline.pipeline import AnimeRecommendationPipeline
from dotenv import load_dotenv

# Set Streamlit page title and layout. This runs once when the app loads.
st.set_page_config(page_title="Anime Recommender", layout="wide")

# Load environment variables (e.g., API keys) from a .env file if present.
load_dotenv()


@st.cache_resource
def init_pipeline():
    """Create and cache the recommendation pipeline.

    The `@st.cache_resource` decorator ensures the expensive pipeline
    initialization (loading vector DB, connecting to LLM) only happens once
    per session — subsequent calls return the cached instance.
    """
    return AnimeRecommendationPipeline()


# Initialize (or fetch cached) pipeline instance
pipeline = init_pipeline()


st.title("Anime Recommender System")

# Simple free-text box where users describe the kind of anime they want.
# Example prompt text helps guide the user to provide useful preferences.
query = st.text_input(
    "Enter your anime preferences e.g.: light hearted anime with school settings"
)

if query:
    # Show a spinner while the recommendation is being generated. This
    # improves UX by indicating background work (retrieval + LLM call).
    with st.spinner("Fetching recommendations for you....."):
        # Delegate to the pipeline which performs retrieval + LLM generation
        response = pipeline.recommend(query)

        # Display the results: a heading and the textual response
        st.markdown("### Recommendations")
        st.write(response)