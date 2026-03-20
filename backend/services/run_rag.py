"""
Run script for the RAG Pipeline

This script demonstrates how to use the RAGPipeline class from rag_pipeline.py
"""

import os
import sys
import time
# Add the parent directory to the path so we can import from config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag_pipeline import RAGPipeline

def main():
    print("Initializing RAG Pipeline...")
    
    # Initialize the pipeline
    pipeline = RAGPipeline()
    
    print("Setting up the pipeline (this might take a while the first time)...")
    # Set up the pipeline (creates or loads embeddings)
    pipeline.setup()
    
    print("RAG Pipeline is ready!")
    print("You can now ask questions. Type 'exit' to quit.")
    
    # Interactive question loop
    while True:
        question = input("\nEnter your question: ")
        
        if question.lower() in ['exit', 'quit', 'q']:
            print("Exiting...")
            break
        
        print("Thinking...")
        start_time = time.time()
        
        # Get the answer
        answer = pipeline.ask(question=question)
        
        elapsed = time.time() - start_time
        print(f"\nAnswer (took {elapsed:.2f} seconds):")
        print("-" * 50)
        print(answer)
        print("-" * 50)

if __name__ == "__main__":
    main()
