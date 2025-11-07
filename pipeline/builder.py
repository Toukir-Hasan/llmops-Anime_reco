"""Build script for the recommendation pipeline.

This script is a simple CLI-style entry point used to construct the
processed CSV and the Chroma vector store used by the application. It is
intended to be run once (or occasionally) when you need to rebuild the
vector database from source CSV data.

Notes:
- Uses `AnimeDataLoader` to read the source CSV, validate required columns,
  and produce a minimal processed CSV with a `combined_info` column.
- Uses `VectorStoreBuilder` to create and persist a Chroma vector store from
  the processed CSV.
"""

from src.data_loader import AnimeDataLoader
from src.vector_store import VectorStoreBuilder
from dotenv import load_dotenv
from utils.logger import get_logger
from utils.custome_exceptions import CustomException

# Load environment variables from a .env file if present. This keeps
# credentials/config out of source control and is safe to call even if no
# .env file exists.
load_dotenv()

logger = get_logger(__name__)


def main():
    """Run the build steps for the recommendation pipeline.

    Steps performed:
    1. Read the original CSV at `data/anime_with_synopsis.csv` and produce
       `data/anime_updated.csv` using `AnimeDataLoader`.
    2. Load the processed CSV into `VectorStoreBuilder` and build/persist
       a Chroma vector store.

    The function logs progress and wraps unexpected exceptions in
    `CustomException` so callers can handle failures uniformly.
    """
    try:
        logger.info("Starting to build pipeline...")

        # Create a data loader that will read the original CSV and produce a
        # trimmed/processed CSV with a `combined_info` column. Paths are
        # relative to the repository root.
        loader = AnimeDataLoader("data/anime_with_synopsis.csv", "data/anime_updated.csv")
        processed_csv = loader.load_and_process()

        logger.info("Data loaded and processed...")

        # Build the vector store from the processed CSV and persist it to disk.
        # The VectorStoreBuilder will take care of chunking and embedding text.
        vector_builder = VectorStoreBuilder(processed_csv)
        vector_builder.build_and_save_vectorstore()

        logger.info("Vector store built successfully.")
        logger.info("Pipeline built successfully.")
    except Exception as e:
        # Log the raw exception and raise a project-specific wrapper exception
        # that can include additional context downstream.
        logger.error(f"Failed to execute pipeline: {str(e)}")
        raise CustomException("Error during pipeline execution", e)


if __name__ == "__main__":
    # When the script is run directly, execute the build steps.
    main()