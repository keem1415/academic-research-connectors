import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import json
from typing import List, Dict

class AcademicConnector:
    """
    Open-source connector for fetching structured scientific papers 
    and generating citations for AI-assisted research workflows.
    """

    def __init__(self):
        self.arxiv_base_url = "http://export.arxiv.org/api/query?"
        self.crossref_base_url = "https://api.crossref.org/works/"

    def search_arxiv(self, query: str, max_results: int = 5) -> List[Dict]:
        """Search arXiv repository and return structured paper metadata."""
        encoded_query = urllib.parse.quote(query)
        url = f"{self.arxiv_base_url}search_query=all:{encoded_query}&start=0&max_results={max_results}"

        req = urllib.request.urlopen(url)
        xml_data = req.read().decode('utf-8')
        root = ET.fromstring(xml_data)

        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        results = []

        for entry in root.findall('atom:entry', ns):
            title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
            summary = entry.find('atom:summary', ns).text.strip().replace('\n', ' ')
            published = entry.find('atom:published', ns).text[:10]
            pdf_url = entry.find('atom:id', ns).text.replace('/abs/', '/pdf/') + ".pdf"
            authors = [author.find('atom:name', ns).text for author in entry.findall('atom:author', ns)]

            results.append({
                "title": title,
                "authors": authors,
                "published_date": published,
                "abstract": summary,
                "pdf_url": pdf_url
            })

        return results

    def get_bibtex_by_doi(self, doi: str) -> str:
        """Fetch ready-to-use BibTeX citation from CrossRef using a DOI."""
        url = f"{self.crossref_base_url}{urllib.parse.quote(doi)}/transform/application/x-bibtex"
        req = urllib.request.Request(url, headers={'User-Agent': 'AcademicConnector/1.0'})
        with urllib.request.urlopen(req) as response:
            return response.read().decode('utf-8')

if __name__ == "__main__":
    research_tool = AcademicConnector()
    print("Fetching latest AI research papers...")
    papers = research_tool.search_arxiv("artificial intelligence scientific discovery", max_results=2)
    print(json.dumps(papers, indent=2))
