from newspaper import Article
import nltk

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

class ContentSummarizer:
    def __init__(self):
        pass

    def get_summary(self, url):
        try:
            print(f"Summarizing: {url}")
            article = Article(url)
            article.download()
            article.parse()
            article.nlp()

            return {
                "title": article.title,
                "summary": article.summary,
                "top_image": article.top_image,
                "status": "success"
            }

        except Exception as e:
            print(f"Failed to summarize {url}: {e}")
            return {
                "title": "Error",
                "summary": "Could not generate a summary for this link. It might be protected or inaccessible.",
                "status": "failed"
            }

if __name__ == "__main__":
    summarizer = ContentSummarizer()
    pass
