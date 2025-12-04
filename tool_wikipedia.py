"""
Tool 3: Wikipedia Search
General knowledge retrieval from Wikipedia
"""
import wikipedia
from typing import Optional, Dict


class WikipediaSearch:
    """Wikipedia search tool for general knowledge queries"""
    
    def __init__(self, sentences: int = 3):
        """
        Initialize Wikipedia search tool
        
        Args:
            sentences: Number of sentences to return in summary
        """
        self.sentences = sentences
        wikipedia.set_lang("en")
    
    def search(self, query: str) -> Dict[str, str]:
        """
        Search Wikipedia for information
        
        Args:
            query: Search query
            
        Returns:
            Dictionary with title, summary, and url
        """
        try:
            # Search for the page
            search_results = wikipedia.search(query, results=1)
            
            if not search_results:
                return {
                    "title": "No results found",
                    "summary": f"No Wikipedia articles found for: {query}",
                    "url": ""
                }
            
            # Get the page
            page = wikipedia.page(search_results[0], auto_suggest=False)
            
            # Get summary
            summary = wikipedia.summary(search_results[0], sentences=self.sentences)
            
            return {
                "title": page.title,
                "summary": summary,
                "url": page.url
            }
            
        except wikipedia.exceptions.DisambiguationError as e:
            # Handle disambiguation pages
            try:
                page = wikipedia.page(e.options[0], auto_suggest=False)
                summary = wikipedia.summary(e.options[0], sentences=self.sentences)
                return {
                    "title": page.title,
                    "summary": summary,
                    "url": page.url
                }
            except:
                return {
                    "title": "Disambiguation error",
                    "summary": f"Multiple articles found. Options: {', '.join(e.options[:5])}",
                    "url": ""
                }
        
        except wikipedia.exceptions.PageError:
            return {
                "title": "Page not found",
                "summary": f"No Wikipedia page exists for: {query}",
                "url": ""
            }
        
        except Exception as e:
            return {
                "title": "Error",
                "summary": f"An error occurred: {str(e)}",
                "url": ""
            }
    
    def query(self, search_query: str) -> str:
        """
        Query Wikipedia and return formatted results
        
        Args:
            search_query: Query to search for
            
        Returns:
            Formatted Wikipedia information
        """
        result = self.search(search_query)
        
        formatted_output = f"Wikipedia: {result['title']}\n\n"
        formatted_output += f"{result['summary']}\n"
        
        if result['url']:
            formatted_output += f"\nSource: {result['url']}"
        
        return formatted_output


def test_wikipedia_tool():
    """Test the Wikipedia search tool"""
    wiki = WikipediaSearch()
    
    test_queries = [
        "Artificial Intelligence",
        "Python programming language",
        "Machine Learning",
        "Quantum Computing"
    ]
    
    print("\n" + "="*60)
    print("TESTING WIKIPEDIA SEARCH TOOL")
    print("="*60 + "\n")
    
    for query in test_queries:
        print(f"Query: {query}")
        print("-" * 60)
        result = wiki.query(query)
        print(result)
        print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    test_wikipedia_tool()
