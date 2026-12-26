from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
import numpy as np

embed = DefaultEmbeddingFunction()   # small model, runs on your laptop, free

sentences = [
    "The pod was killed because it used too much memory",
    "Container exceeded its RAM limit and was terminated",
    "The image tag does not exist in the registry",
    "I love eating pizza on Fridays",
]
vectors = embed(sentences)           # one list of numbers per sentence
print("numbers per sentence:", len(vectors[0]))

def similarity(a, b):                # cosine similarity
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

for i in range(1, len(sentences)):   # compare each one with sentence 0
    print(round(float(similarity(vectors[0], vectors[i])), 2), sentences[i])