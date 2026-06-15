from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings 
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
load_dotenv()



def ask_video(video_id, question):

# video_id = "Gfr50f6ZBvo" # only the ID, not full URL
  try:

    api = YouTubeTranscriptApi()
    # If you don’t care which language, this returns the “best” one
    transcript_list = api.fetch(video_id, languages=["en"])

    # Flatten it to plain text
    transcript = " ".join(chunk.text for chunk in transcript_list)

#STEP 2 SPLITTING THE TRANSSCRIPT
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.create_documents([transcript])
   # print(chunks[0])

#STEP 3=> CONVERTING THE CHUNKS TO VECTORS AND STORING IN VECTOR DATABASE
    embeddingModel=HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
    vectorStore=FAISS.from_documents(
       chunks,
       embeddingModel
    )
    
    retriever = vectorStore.as_retriever(
        search_type="similarity", 
        search_kwargs={"k": 4}
        )   
    
    # question = "Can you summarize the video"
    
    def format_docs(retrieved_docs):
       context_text = "\n\n".join(
           doc.page_content for doc in retrieved_docs
        )
       return context_text

    prompt = PromptTemplate(
       template="""
       You are a helpful assistant.

       Answer only from the provided context.

       Context:
       {context}

       Question:
       {question}
       """,
       input_variables=["context", "question"]
    )
    
    model = ChatGoogleGenerativeAI(
     model="gemini-2.5-flash"
    )
    
    parallel_chain = RunnableParallel(
      context=retriever | RunnableLambda(format_docs),
      question=RunnablePassthrough()
    )
   
    parser = StrOutputParser()
   
    main_chain = parallel_chain | prompt | model | parser
   
    result= main_chain.invoke(question)

    return result

  except TranscriptsDisabled:
    return "No captions available for this video."
    
    


    
#WITHOUT CHAIN     
# from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings, ChatOpenAI
# from langchain_community.vectorstores import FAISS
# from langchain_core.prompts import PromptTemplate
# from langchain_huggingface import HuggingFaceEmbeddings 
# from langchain_google_genai import ChatGoogleGenerativeAI
# from dotenv import load_dotenv
# load_dotenv()




# video_id = "Gfr50f6ZBvo" # only the ID, not full URL
# try:

#     api = YouTubeTranscriptApi()
#     # If you don’t care which language, this returns the “best” one
#     transcript_list = api.fetch(video_id, languages=["en"])

#     # Flatten it to plain text
#     transcript = " ".join(chunk.text for chunk in transcript_list)

# #STEP 2 SPLITTING THE TRANSSCRIPT
#     splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
#     chunks = splitter.create_documents([transcript])
#    # print(chunks[0])

# #STEP 3=> CONVERTING THE CHUNKS TO VECTORS AND STORING IN VECTOR DATABASE
#     embeddingModel=HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')
#     vectorStore=FAISS.from_documents(
#        chunks,
#        embeddingModel
#     )

#     texts = [doc.page_content for doc in chunks]
   
#     vectors = embeddingModel.embed_documents(texts)
   
#     # print(vectors)
#     # print("Number of chunks:", len(chunks))
#     # print("Vector dimension:", len(vectors[0]))
    
#     #STEP 4=> RETRIEVING THE MOST RELEVANT CHUNK BASED ON A QUERY
#     retriever = vectorStore.as_retriever(
#         search_type="similarity", 
#         search_kwargs={"k": 4}
#         )   
#     # results = retriever.invoke("What is deep mind?")
#     # for doc in results:
#     #  print(doc.page_content)
#     #  print()
    
#     #STEP 5=> GENERATING ANSWER USING LLM
#     model = ChatGoogleGenerativeAI(model='gemini-2.5-flash')
#     prompt_template =PromptTemplate(
#     template="""
#       You are a helpful assistant.
#       Answer ONLY from the provided transcript context.
#       If the context is insufficient, just say you don't know.

#       {context}
#       Question: {question}
#     """,
#     input_variables = ['context', 'question']
#     )
#     question = "is the topic of taj mahal discussed in this video? if yes then what was discussed"
#     retrieved_docs = retriever.invoke(question)
    
#     context_text = "\n\n".join(doc.page_content for doc in retrieved_docs) #concatenate the retrieved documents into a single context string
#     final_prompt = prompt_template.invoke({"context": context_text, "question": question})
#     # print("Final Prompt:", final_prompt)
#     answer = model.invoke(final_prompt)
#     print("Answer:", answer)

# except TranscriptsDisabled:
#     print("No captions available for this video.")