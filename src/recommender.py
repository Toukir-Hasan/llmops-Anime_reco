"""
This module implements an anime recommendation system using LangChain and Groq.
It combines vector similarity search with LLM-powered natural language understanding
to provide personalized anime recommendations based on user queries.
"""

from langchain.chains import RetrievalQA
from langchain_groq import ChatGroq
from src.prompt_templet import get_anime_prompt

class AnimeRecommender:
    """
    A class that provides anime recommendations using a combination of 
    vector search and LLM-powered analysis.

    This recommender uses:
    - Groq LLM for natural language understanding
    - Custom prompt template for anime-specific recommendations
    - Vector similarity search to find relevant anime entries
    """

    def __init__(self, retriever, api_key: str, model_name: str):
        """
        Initialize the anime recommender with a vector retriever and Groq API settings.

        Args:
            retriever: Vector store retriever for finding similar anime
            api_key: Groq API key for LLM access
            model_name: Name of the Groq model to use
        """
        # Initialize Groq LLM with temperature=0 for consistent outputs
        self.llm = ChatGroq(api_key=api_key, model=model_name, temperature=0)
        # Load the custom anime recommendation prompt template
        self.prompt = get_anime_prompt()

        # Create a QA chain that combines:
        # 1. Vector similarity search (retriever)
        # 2. Our custom anime prompt
        # 3. Groq LLM for generating recommendations
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            # "stuff" chain type concatenates all retrieved docs into one prompt
            chain_type="stuff",
            retriever=retriever,
            # Include source documents in output for reference
            return_source_documents=True,
            # Pass our custom anime prompt to the chain
            chain_type_kwargs={"prompt": self.prompt}
        )

    def get_recommendation(self, query: str):
        """
        Get personalized anime recommendations based on a user query.

        Args:
            query: User's request/preferences for anime recommendations
                  (e.g., "Show me anime like Naruto" or 
                   "I want a romantic comedy with school setting")

        Returns:
            str: A natural language response with anime recommendations
                 based on the query and similar anime in the database
        """
        # Process query through the QA chain and return the generated recommendation
        result = self.qa_chain({"query": query})
        return result['result']