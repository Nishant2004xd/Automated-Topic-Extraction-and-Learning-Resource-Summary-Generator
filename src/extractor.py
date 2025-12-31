from keybert import KeyBERT
from rake_nltk import Rake
import pandas as pd
import os

class TopicExtractor:
    def __init__(self, domain_keywords_path=None):
        print("Loading KeyBERT model... (this may take a moment)")
        self.kw_model = KeyBERT()
        self.rake = Rake()
        self.domain_keywords = set()

        if domain_keywords_path and os.path.exists(domain_keywords_path):
            try:
                df = pd.read_csv(domain_keywords_path)
                self.domain_keywords = set(df['keyword'].str.lower().tolist())
                print(f"Loaded {len(self.domain_keywords)} domain-specific keywords.")
            except Exception as e:
                print(f"Warning: Could not load domain keywords: {e}")

    def extract_with_keybert(self, text, top_n=5):
        keywords = self.kw_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 2),
            stop_words='english',
            top_n=top_n
        )
        return keywords

    def extract_with_rake(self, text, top_n=5):
        self.rake.extract_keywords_from_text(text)
        ranked_phrases = self.rake.get_ranked_phrases_with_scores()

        unique_phrases = []
        seen = set()
        for score, phrase in ranked_phrases:
            if phrase not in seen and len(phrase) > 3:
                unique_phrases.append(phrase)
                seen.add(phrase)
            if len(unique_phrases) >= top_n:
                break
        return unique_phrases

    def hybrid_extraction(self, text, top_n=10):
        bert_keywords = self.extract_with_keybert(text, top_n=top_n)
        final_topics = {k: v for k, v in bert_keywords}

        rake_keywords = self.extract_with_rake(text, top_n=top_n)

        for kw in rake_keywords:
            if kw in final_topics:
                final_topics[kw] = min(1.0, final_topics[kw] + 0.1)
            else:
                final_topics[kw] = 0.35

        for domain_kw in self.domain_keywords:
            if domain_kw in text.lower():
                if domain_kw in final_topics:
                    final_topics[domain_kw] = 0.95
                else:
                    final_topics[domain_kw] = 0.85

        sorted_topics = sorted(final_topics.items(), key=lambda item: item[1], reverse=True)
        return sorted_topics[:top_n]


if __name__ == "__main__":
    extractor = TopicExtractor()

    sample_text = """
    In this lecture we discuss Neural Networks. Neural Networks are used in deep learning. 
    Deep learning is a subset of machine learning. The backpropagation algorithm is crucial.
    backpropagation backpropagation backpropagation.
    """

    topics = extractor.hybrid_extraction(sample_text)
    print("Extracted Topics:")
    for topic, score in topics:
        print(f"{topic}: {score:.4f}")
