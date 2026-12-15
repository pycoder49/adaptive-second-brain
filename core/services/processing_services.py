from sqlalchemy.orm import Session

from database.db_access import document_access
from core.entities import document_entity

from config.settings import settings
from config.r2_client import s3_client

from typing import List
from openai import OpenAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

import pdfplumber
import io

import logging


logger = logging.getLogger(__name__)


# exxtracting text from the document asynchronously after upload
def vectorize_document(doc_data: dict, user_id: int, db: Session) -> None:
    """
    Vectorizes the uploaded document in R2 storage and updates the processing status in the database.

    :param doc_data: A dictionary containing document data
        {   "document_id": int,
            "r2_key": str,
        }
    :param user_id: The ID of the user who uploaded the document
    :param db: Database session

    :return: None
    """
    logger.info(f"Starting vectorization for document with R2 key {doc_data['r2_key']} for user {user_id}")

    # @TODO: update processing status to processing in the database before starting

    # fetching the document from R2 using the r2_key
    try:
        pdf_text = _extract_text_from_document(doc_data['r2_key'])

        if not pdf_text.strip():
            logger.error(f"No text extracted from document with R2 key {doc_data['r2_key']}")
            return
    except Exception as e:
        logger.error(f"Error extracting text from document with R2 key {doc_data['r2_key']}: {e}")

        #TODO: update processing status to error in the database
        
        return

    # chunking the extracted text
    chunks = _chunk_text(pdf_text)

    # creating embeddings for the chunks
    embeddings = _embed_chunks(chunks)

    # saving the embeddings in the vector database


def _extract_text_from_document(r2_key: str) -> str:
    """
    Extracts text from a PDF document stored in R2.

    :param r2_key: The R2 key of the document

    :return: The extracted text from the PDF document
    """
    logger.info(f"Extracting text from document in R2 with key {r2_key}")
    try:
        document_object = s3_client.get_object(Bucket=settings.BUCKET_NAME, Key=r2_key,)
        doc_bytes = document_object["Body"].read()

        # using pdfplumber to extract text from the pdf document
        with pdfplumber.open(io.BytesIO(doc_bytes)) as pdf:
            full_text = ""
            for page in pdf.pages:
                full_text += (page.extract_text() or "") + "\n"
                # "" avoid None type error in case there's no text extracted
        
        return full_text
    except Exception as e:
        # @TODO: update processing status to error in the database
        
        # raise an exception to indicate failure in text extraction
        raise


def _chunk_text(
        text: str,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
) -> List[str]:
    """
    Chunks the input text into smaller pieces using RecursiveCharacterTextSplitter.

    :param text: The input text to be chunked
    :param chunk_size: The maximum size of each chunk
    :param chunk_overlap: The number of overlapping characters between chunks

    :return: A list of text chunks
    """
    logger.info(f"Chunking text into pieces of size {chunk_size} with overlap of {chunk_overlap}")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_text(text)
    return chunks


def _embed_chunks(chunks: List[str]) -> List[List[float]]:
    """
    Generates embeddings for a list of text chunks.

    :param chunks: A list of text chunks to be embedded

    :return: A list of embeddings corresponding to the input text chunks
    """
    logger.info(f"Generating embeddings for {len(chunks)} text chunks")

    # defining the embedding model
    try:
        client = OpenAI()
        embeddings = []
        for chunk in chunks:
            response = client.embeddings.create(
                input=chunk,
                model="text-embedding-3-small"
            )
            embedding_vector = response.data[0].embedding
            embeddings.append(embedding_vector)
        
        return embeddings
    except Exception as e:
        logger.error(f"Error generating embeddings for document chunks: {e}")
        return []
