import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import client, embeddings, CSV_FILE_PATH, Problem_CSV_FILE_PATH, CHROMA_PERSIST_DIRECTORY
import time
import pickle
from tqdm import tqdm
# --- MODIFICATION: Import the official CSVLoader ---
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain.chains import create_retrieval_chain, create_history_aware_retriever
from langchain.chains.combine_documents import create_stuff_documents_chain


class ChatHistoryModel:
    def __init__(self):
        self.chat_history = []
        self.vector_store = None
        self.llm = client
        self.embeddings = embeddings
        self.rag_chain = None

    # --- MODIFICATION: Swapped out the pandas loader for the simpler CSVLoader ---
    def _load_csv_as_documents(self, file_path):
        """Loads a CSV file using the official LangChain CSVLoader."""
        print("Using official CSVLoader...")
        # You can customize this loader with arguments like source_column
        # or csv_args if needed.
        loader = CSVLoader(file_path=file_path, encoding="utf-8")
        return loader.load()
    # --- END OF MODIFICATION ---

    # NOTE: This entire method for batching and RAG setup remains UNCHANGED.
    # It works perfectly with the documents produced by CSVLoader.
    def setup_rag_chain_from_csv(self, file_path, index_path="faiss_index", batch_size=100, delay_seconds=1):
        """
        Loads or creates a vector store, handling large files by batching to avoid API rate limits.
        """
        import logging
        
        if os.path.exists(index_path):
            print(f"✅ Loading existing vector store from '{index_path}'...")
            try:
                self.vector_store = FAISS.load_local(
                    index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                logging.info("✅ FAISS index loaded successfully")
            except (KeyError, AttributeError, pickle.UnpicklingError) as e:
                logging.warning(f"⚠️ Failed to load existing FAISS index (likely Pydantic version mismatch): {e}")
                logging.info("🔄 Deleting old index and regenerating with current Pydantic version...")
                import shutil
                shutil.rmtree(index_path)
                # Set to None to trigger regeneration below
                self.vector_store = None
        
        if not os.path.exists(index_path) or self.vector_store is None:
            print(f"🚫 No existing vector store found. Creating a new one...")
            
            # This call now uses the new _load_csv_as_documents method
            docs = self._load_csv_as_documents(file_path)
            
            if not docs:
                raise ValueError("CSV processing resulted in no documents.")
            
            print(f"🧠 Creating embeddings in batches to respect API limits...")
            
            # --- BATCHING LOGIC (STAYS THE SAME) ---
            first_batch = docs[:batch_size]
            self.vector_store = FAISS.from_documents(first_batch, self.embeddings)
            
            remaining_docs = docs[batch_size:]
            num_batches = len(remaining_docs) // batch_size + (1 if len(remaining_docs) % batch_size else 0)
            
            for i in tqdm(range(num_batches), desc="Embedding Batches"):
                start_index = i * batch_size
                end_index = start_index + batch_size
                batch = remaining_docs[start_index:end_index]
                
                if batch:
                    self.vector_store.add_documents(batch)
                    time.sleep(delay_seconds)
            
            print(f"💾 Saving vector store to '{index_path}' for future use...")
            self.vector_store.save_local(index_path)

        self._build_rag_chain()
        print("\n✅ RAG chain is ready.")

    def _build_rag_chain(self):
        import logging
        try:
            logging.info("🔧 Step 1: Creating base retriever...")
            base_retriever = self.vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 5})
            logging.info("✅ Base retriever created")
            
            logging.info("🔧 Step 2: Creating contextualize prompt...")
            contextualize_prompt = ChatPromptTemplate.from_messages([("system", "Given a chat history and the latest user question, formulate a standalone question which can be understood without the chat history. Do NOT answer the question, just reformulate it if needed and otherwise return it as is."), MessagesPlaceholder("chat_history"), ("human", "{input}"),])
            logging.info("✅ Contextualize prompt created")
            
            logging.info("🔧 Step 3: Creating history aware retriever...")
            history_aware_retriever = create_history_aware_retriever(self.llm, base_retriever, contextualize_prompt)
            logging.info("✅ History aware retriever created")
            
            logging.info("🔧 Step 4: Creating QA prompt...")
            qa_prompt = ChatPromptTemplate.from_messages([("system", "You are an IT Ticket assistant for question-answering tasks. Use the following pieces of retrieved context to answer the question. If you don't know the answer, just say that you don't know.If data not available try to Answer from the web solutions precisely.\n\nContext: {context}"), MessagesPlaceholder("chat_history"), ("human", "{input}"),])
            logging.info("✅ QA prompt created")
            
            logging.info("🔧 Step 5: Creating stuff documents chain...")
            Youtube_chain = create_stuff_documents_chain(self.llm, qa_prompt)
            logging.info("✅ Stuff documents chain created")
            
            logging.info("🔧 Step 6: Creating final retrieval chain...")
            self.rag_chain = create_retrieval_chain(history_aware_retriever, Youtube_chain)
            logging.info("✅ RAG chain fully created")
        except Exception as e:
            logging.error(f"❌ Error in _build_rag_chain at step: {e}")
            raise

    def get_data(self, question):
        import logging
        try:
            if not self.rag_chain:
                return "Please load documents first using `set_documents()`."
            
            logging.info(f"🔧 Invoking RAG chain with question: '{question}'")
            logging.info(f"🔧 Chat history length: {len(self.chat_history)}")
            
            response = self.rag_chain.invoke({"input": question, "chat_history": self.chat_history})
            
            logging.info("✅ RAG chain invocation successful")
            logging.info(f"🔧 Adding to chat history...")
            
            self.chat_history.extend([HumanMessage(content=question), AIMessage(content=response["answer"])])
            
            logging.info("✅ Chat history updated")
            return response["answer"]
        except Exception as e:
            logging.error(f"❌ Error in get_data: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def get_chat_history(self):
        return self.chat_history
    
    def delete_chat_history(self):
        self.chat_history = []
        print("Chat history cleared.")
    
if __name__ == "__main__":
    rag_model = ChatHistoryModel()
    rag_model.setup_rag_chain_from_csv(CSV_FILE_PATH, index_path="faiss_index")

    question = "Tickets having PLC Issue"

    # --- START DEBUGGING ---
    print("\n--- DEBUGGING RETRIEVER ---")
    retriever = rag_model.vector_store.as_retriever()
    retrieved_docs = retriever.invoke(question) # Use the full, original question
    
    print(f"Found {len(retrieved_docs)} documents for the query.")
    if not retrieved_docs:
        print("The retriever found NO documents. This is the source of the problem.")
    else:
        # Print the content of each retrieved document
        for i, doc in enumerate(retrieved_docs):
            print(f"\n--- Document {i+1} ---")
            print(doc.page_content)
            print("-" * 20)
    print("--- END DEBUGGING ---\n")
    # --- END DEBUGGING ---

    # Now, run the actual chain
    answer = rag_model.get_data(question)
    print(f"Final Answer: {answer}")