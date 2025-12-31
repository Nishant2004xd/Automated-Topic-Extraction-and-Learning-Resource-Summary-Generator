from serpapi import GoogleSearch
import os

class WebResourceFetcher:
    def __init__(self, api_keys):
        self.api_keys = api_keys
        self.current_key_index = 0

    def _get_current_key(self):
        if not self.api_keys:
            raise ValueError("No SerpAPI keys provided.")
        return self.api_keys[self.current_key_index]

    def _rotate_key(self):
        self.current_key_index = (self.current_key_index + 1) % len(self.api_keys)
        print(f"(!) Switching to API Key index: {self.current_key_index}")

    def fetch_links(self, query, num_results=3):
        attempt_count = 0
        max_attempts = len(self.api_keys)

        while attempt_count < max_attempts:
            try:
                print(f"Searching for: '{query}' using Key #{self.current_key_index}")

                params = {
                    "engine": "google",
                    "q": query + " tutorial explanation",
                    "api_key": self._get_current_key(),
                    "num": num_results
                }

                search = GoogleSearch(params)
                results = search.get_dict()

                if "error" in results:
                    raise Exception(results["error"])

                links = []
                if "organic_results" in results:
                    for item in results["organic_results"]:
                        links.append({
                            "title": item.get("title"),
                            "link": item.get("link"),
                            "snippet": item.get("snippet", "")
                        })
                return links

            except Exception as e:
                print(f"Error with key {self.current_key_index}: {e}")
                self._rotate_key()
                attempt_count += 1

        print("All API keys exhausted or failed.")
        return []

if __name__ == "__main__":
    pass
