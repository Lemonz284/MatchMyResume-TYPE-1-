from sentence_transformers import SentenceTransformer, util

# Load a pretrained model
model = SentenceTransformer('all-MiniLM-L6-v2')

# Encode sentences
sentence1 = "I love Python programming"
sentence2 = "java development is my passion"

emb1 = model.encode(sentence1, convert_to_tensor=True)
emb2 = model.encode(sentence2, convert_to_tensor=True)

# Compute similarity
similarity_score = util.cos_sim(emb1, emb2)
print("Similarity:", similarity_score.item())
