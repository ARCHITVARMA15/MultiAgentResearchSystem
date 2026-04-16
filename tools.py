from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os 
from dotenv import load_dotenv
from rich import print

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
@tool
def web_search(query :str)->str:
    """
    Search the web for recent and reliable information on the topic. Returns Titles, URLs and snippets
    """

    results = tavily.search(query=query,max_results=5)
    #formatting the output correctly 

    out =[]
    for r in results['results']:
        out.append(
            f'Title:{r["title"]}\nURL:{r["url"]}\nSnippet:{r["content"][:300]}\n'
        )
    return "\n-----\n".join(out)


@tool
def scrape_url(url : str)->str:
    """
    Scrape and return clean text content from a given URL for a deeper reading.
    """
    try:
        resp = requests.get(url,timeout=8,headers={"User-Agent":"Mozilla/5.0"})
        soup = BeautifulSoup(resp.text,'html.parser')
        for tag in soup(["script","style","nav", "footer"]):
            tag.decompose()
        return soup.get_text(separator=" ",strip=True)[:3000]

    except Exception as e:
        return f"Error scraping URL: {str(e)}"


if __name__ == "__main__":
    print(web_search.invoke("What is the recent news of war?"))
    print(scrape_url.invoke("https://timesofindia.indiatimes.com/sports/cricket/ipl-live-srh-vs-rr-ipl-2026-live-score-sunrisers-hyderabad-vs-rajasthan-royals-cricket-match-ipl-scorecard-ball-to-ball-commentary-playing-11-cricket-news/liveblog/130235562.cms"))










