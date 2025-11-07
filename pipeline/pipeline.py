"""Pipeline for producing anime recommendations.

This module wires together the vector store and the LLM-based recommender
so callers can request recommendations with a single method call.

High-level steps performed by the pipeline:
1. Load or open an existing Chroma vector store (via `VectorStoreBuilder`).
2. Create a retriever from the vector store for similarity searches.
3. Initialize the `AnimeRecommender` with the retriever and LLM config.
4. Provide a `recommend` method that returns an LLM-generated recommendation
   for a provided user query.
"""

from src.vector_store import VectorStoreBuilder
from src.recommender import AnimeRecommender
from config.config import GROQ_API_KEY, MODEL_NAME
from utils.logger import get_logger
from utils.custome_exceptions import CustomException

logger = get_logger(__name__)


class AnimeRecommendationPipeline:
    """Orchestrates vector search + LLM recommendation.

    This class hides the wiring between the persistent vector store and the
    LLM-based recommender. Callers instantiate the pipeline and call
    `recommend(query)` to receive a natural-language recommendation string.
    """

    def __init__(self, persist_dir: str = "chroma_db"):
        """Initialize and wire components needed for recommendations.

        Args:
            persist_dir: Directory where the Chroma vector DB is stored.

        Behavior:
            - Attempts to open an existing Chroma DB from `persist_dir`.
            - Constructs a retriever and an `AnimeRecommender` using
              GROQ API credentials and model name from config.
            - Raises `CustomException` if initialization fails.
        """
        try:
            logger.info("Initializing Recommendation Pipeline")

            # VectorStoreBuilder is responsible for creating/loading the
            # Chroma vector store. `csv_path` is empty here which implies the
            # vector DB should already exist at `persist_dir` (or builder will
            # handle creation elsewhere). Adjust if you want the pipeline to
            # build the DB from CSV automatically.
            vector_builder = VectorStoreBuilder(csv_path="", persist_dir=persist_dir)

            # Convert the Chroma DB into a retriever object used for similarity search
            retriever = vector_builder.load_vector_store().as_retriever()

            # Initialize the recommendation engine which combines the retriever
            # with an LLM (Groq) using credentials from `config`.
            self.recommender = AnimeRecommender(retriever, GROQ_API_KEY, MODEL_NAME)

            logger.info("Pipeline initialized successfully.")

        except Exception as e:
            # Log and wrap any exception in the project's CustomException type
            logger.error(f"Failed to initialize pipeline: {str(e)}")
            raise CustomException("Error during pipeline initialization", e)

    def recommend(self, query: str) -> str:
        """Return an anime recommendation for the given user query.

        Args:
            query: Natural language string describing user preferences or request.

        Returns:
            A natural-language recommendation string produced by the LLM.

        Errors:
            Any exception raised while generating recommendations is wrapped in
            `CustomException` to provide consistent error handling.
        """
        try:
            logger.info(f"Received a query: {query}")

            # Delegate to the recommender which will perform retrieval + LLM call
            recommendation = self.recommender.get_recommendation(query)

            logger.info("Recommendation generated successfully.")
            return recommendation
        except Exception as e:
            logger.error(f"Failed to get recommendation: {str(e)}")
            raise CustomException("Error during getting recommendation", e)

        

