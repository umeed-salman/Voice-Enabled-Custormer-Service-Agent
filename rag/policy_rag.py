"""
RAG System for Return Policies
Uses sentence transformers and FAISS for vector search
"""

import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from typing import List, Tuple
import os
import pickle
from data.return_policies import RETURN_POLICIES

class ReturnPolicyRAG:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.policies = RETURN_POLICIES
        self.embeddings = None
        self.index = None
        
        # Get absolute paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.index_path = os.path.join(current_dir, "policy_index.faiss")
        self.embeddings_path = os.path.join(current_dir, "policy_embeddings.pkl")
        
        # Create RAG directory if it doesn't exist
        os.makedirs(current_dir, exist_ok=True)
        
        self._build_index()
    
    def _build_index(self):
        """Build or load the FAISS index"""
        if os.path.exists(self.index_path) and os.path.exists(self.embeddings_path):
            # Load existing index
            self.index = faiss.read_index(self.index_path)
            with open(self.embeddings_path, 'rb') as f:
                self.embeddings = pickle.load(f)
        else:
            # Build new index
            print("Building policy embeddings...")
            self.embeddings = self.model.encode(self.policies)
            
            # Create FAISS index
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
            
            # Normalize embeddings for cosine similarity
            normalized_embeddings = self.embeddings / np.linalg.norm(self.embeddings, axis=1, keepdims=True)
            self.index.add(normalized_embeddings.astype(np.float32))
            
            # Save index and embeddings
            faiss.write_index(self.index, self.index_path)
            with open(self.embeddings_path, 'wb') as f:
                pickle.dump(self.embeddings, f)
            
            print(f"Built index with {len(self.policies)} policies")
    
    def retrieve_policies(self, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
        """Retrieve top-k most relevant policies for a query"""
        # Encode query
        query_embedding = self.model.encode([query])
        
        # Normalize for cosine similarity
        query_embedding = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
        
        # Search
        scores, indices = self.index.search(query_embedding.astype(np.float32), top_k)
        
        # Return policies with scores
        results = []
        for i, (idx, score) in enumerate(zip(indices[0], scores[0])):
            if idx < len(self.policies):  # Safety check
                results.append((self.policies[idx], float(score)))
        
        return results
    
    def get_return_eligibility(self, item_type: str, purchase_date: str, condition: str, reason: str) -> dict:
        """Determine return eligibility based on item details"""
        # Create query from item details
        query = f"{item_type} return {condition} {reason} purchased {purchase_date}"
        
        # Retrieve relevant policies
        relevant_policies = self.retrieve_policies(query, top_k=5)
        
        # Simple rule-based eligibility check (can be enhanced with ML)
        eligibility_score = 0
        reasons = []
        
        for policy, score in relevant_policies:
            if score > 0.3:  # Threshold for relevance
                if "cannot be returned" in policy.lower() or "final sale" in policy.lower():
                    if any(keyword in item_type.lower() for keyword in ["sale", "clearance"]):
                        eligibility_score -= 0.5
                        reasons.append(f"Item may be final sale: {policy}")
                elif "can be returned" in policy.lower() or "returns are accepted" in policy.lower():
                    eligibility_score += 0.3
                    reasons.append(f"Eligible under policy: {policy}")
                
                if "defective" in reason.lower() or "damaged" in reason.lower():
                    if "defective" in policy.lower() or "damaged" in policy.lower():
                        eligibility_score += 0.5
                        reasons.append(f"Defective item policy: {policy}")
        
        # Determine final eligibility
        is_eligible = eligibility_score > 0
        confidence = min(abs(eligibility_score), 1.0)
        
        return {
            "eligible": is_eligible,
            "confidence": confidence,
            "reasons": reasons,
            "relevant_policies": [policy for policy, score in relevant_policies if score > 0.2],
            "recommendation": "Approved" if is_eligible else "Denied"
        }
    
    def search_policies(self, query: str) -> str:
        """Search policies and return formatted response"""
        results = self.retrieve_policies(query, top_k=3)
        
        if not results:
            return "No relevant policies found for your query."
        
        response = "Here are the relevant return policies:\n\n"
        for i, (policy, score) in enumerate(results, 1):
            response += f"{i}. {policy}\n"
        
        return response
