from openai import OpenAI
import json
import os
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from .utils import load_json, save_json

class TaxonomyManager:
    def __init__(self, seed_file, state_file, api_key):
        self.client = OpenAI(api_key=api_key)
        self.seed_file = seed_file
        self.state_file = state_file
        
        # Load state or seed
        if os.path.exists(state_file):
            self.taxonomy = load_json(state_file)
        else:
            self.taxonomy = load_json(seed_file)
            if not self.taxonomy:
                 # Fallback if seed file is missing or empty
                 self.taxonomy = {
                    "issues": [],
                    "requests": [],
                    "noise": ["Good", "Bad", "Nice app"] 
                 }
            save_json(self.taxonomy, state_file)
            
        self.categories = self.taxonomy.get("issues", []) + self.taxonomy.get("requests", [])
        self.noise = self.taxonomy.get("noise", [])

    def is_noise(self, text):
        """Simple check if text is noise."""
        # improve this with embedding check later if needed
        if len(text.split()) < 3: # Very short reviews are often noise
            return True
        return False
        
    def classify_and_fold(self, review_text):
        """
        Classify a review into an existing category or create a new one.
        Returns: (category, is_new)
        """
        if self.is_noise(review_text):
            return "Noise", False

        # 1. First pass: use LLM to find best match or propose new
        completion = self.client.chat.completions.create(
            model="gpt-3.5-turbo", # or gpt-4 for better results
            messages=[
                {"role": "system", "content": f"""
You are a taxonomy expert. Classify the User Review into one of the Existing Categories.
If the review describes an issue strictly semantically identical to an existing category, use that category.
If the review describes a NEW issue not covered by the list, propose a concise new category name (max 5 words).
If the review is generic praise/complaint (e.g. "Good app", "Useless"), classify as "Noise".

Existing Categories:
{", ".join(self.categories)}
"""},
                {"role": "user", "content": f"User Review: {review_text}"}
            ],
            temperature=0.0
        )
        
        content = completion.choices[0].message.content.strip()
        
        # Check if LLM returned an existing category
        if content in self.categories:
            return content, False
        if content == "Noise":
            return "Noise", False
        # Validate if the LLM-proposed category is truly new or synonymous with existing ones.
        # Use embedding checks in future iterations for stricter semantic uniqueness.
        return content, True

    def add_category(self, category, cat_type="issues"):
        if category not in self.categories:
            self.categories.append(category)
            if cat_type not in self.taxonomy:
                self.taxonomy[cat_type] = []
            self.taxonomy[cat_type].append(category)
            save_json(self.taxonomy, self.state_file)
