"""
This module handles the creation and management of a vector store for anime data.
It uses Chroma as the vector database and HuggingFace's all-MiniLM-L6-v2 model
for generating embeddings from text data.
"""

from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_huggingface import HuggingFaceEmbeddings

from dotenv import load_dotenv
# Load environment variables if any are needed
load_dotenv()

class VectorStoreBuilder:
    """
    A class to build and manage a Chroma vector store for anime data.
    Handles loading CSV data, converting text to embeddings, and persisting
    the vector store to disk.
    """

    def __init__(self, csv_path: str, persist_dir: str = "chroma_db"):
        """
        Initialize the vector store builder.

        Args:
            csv_path: Path to the CSV file containing anime data
            persist_dir: Directory where the vector store will be saved (default: "chroma_db")
        """
        # Store the path to the input CSV file
        self.csv_path = csv_path
        # Directory where the Chroma database will be saved
        self.persist_dir = persist_dir
        # Initialize the embedding model (all-MiniLM-L6-v2 for good quality/speed balance)
        self.embedding = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    def build_and_save_vectorstore(self):
        """
        Create and persist a new vector store from the CSV data.
        
        Steps:
        1. Load the CSV file
        2. Split text into chunks
        3. Convert text chunks to embeddings
        4. Save the vector store to disk
        """
        # Create a CSV loader that reads the file with UTF-8 encoding
        # No metadata columns are extracted from the CSV
        loader = CSVLoader(
            file_path=self.csv_path,
            encoding='utf-8',
            metadata_columns=[]
        )

        # Load all documents from the CSV
        data = loader.load()

        # Split documents into 1000-character chunks with no overlap
        # This helps manage token limits and creates reasonably-sized text segments
        splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
        texts = splitter.split_documents(data)

        # Create a new Chroma database from the text chunks using our embedding model
        db = Chroma.from_documents(texts, self.embedding, persist_directory=self.persist_dir)
        # Save the database to disk
        db.persist()

    def load_vector_store(self):
        """
        Load an existing vector store from disk.

        Returns:
            Chroma: A Chroma vector store instance loaded from persist_directory
        """
        # Load and return the Chroma database with our embedding model
        return Chroma(persist_directory=self.persist_dir, embedding_function=self.embedding)