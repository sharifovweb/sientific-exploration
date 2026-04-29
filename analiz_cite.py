import requests
from bs4 import BeautifulSoup
import json
import os
import re

def get_article_data(url):
    try:
        response = requests.get(url, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        data = {}
        data['url'] = url
        
        # Meta tags
        title_meta = soup.find("meta", {"name": "citation_title"})
        data['title'] = title_meta["content"] if title_meta else soup.title.string.strip()
        
        author_metas = soup.find_all("meta", {"name": "citation_author"})
        data['authors'] = [m["content"] for m in author_metas] if author_metas else ["Unknown Author"]
        
        date_meta = soup.find("meta", {"name": "citation_publication_date"})
        data['date'] = date_meta["content"] if date_meta else "2026-04-25"
        
        # Direct PDF Download Link
        pdf_meta = soup.find("meta", {"name": "citation_pdf_url"})
        data['pdf_download_url'] = pdf_meta["content"] if pdf_meta else ""
        data['pdf_url'] = data['pdf_download_url'] # Compatibility with myfunc.py
        
        # PDF View Link
        galley_link = soup.find("a", class_="obj_galley_link pdf")
        data['pdf_view_url'] = galley_link["href"] if galley_link else data['pdf_download_url']
        
        # Issue info (Fixed for OJS 3)
        issue_div = soup.find("div", class_="item issue")
        if issue_div:
            issue_tag = issue_div.find("a", class_="title")
        else:
            issue_tag = soup.find("a", class_="issue") # Fallback
            
        issue_text = issue_tag.get_text(strip=True) if issue_tag else "Journal Issue"
        data['issue'] = issue_text
        data['issue_url'] = issue_tag["href"] if issue_tag and issue_tag.has_attr("href") else ""
        
        # Save to JSON
        os.makedirs("JSON_Files", exist_ok=True)
        safe_title = re.sub(r'[\\/*?:"<>|]', "", data['title'][:30])
        with open(f"JSON_Files/{safe_title}.json", 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
            
        return data
    except Exception as e:
        print(f"Scraping error: {e}")
        return None

def parse_issue_links(issue_url):
    """Extracts all article links from an issue page"""
    try:
        response = requests.get(issue_url, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        links = []
        # OJS 3 structure
        items = soup.find_all("div", class_="obj_article_summary")
        for item in items:
            link_tag = item.find("a")
            if link_tag and link_tag.get("href"):
                links.append(link_tag["href"])
        
        # Fallback for other OJS versions
        if not links:
            for a in soup.find_all("a"):
                href = a.get("href", "")
                if "/article/view/" in href and not "/download/" in href:
                    if href not in links:
                        links.append(href)
        return list(dict.fromkeys(links)) # Remove duplicates
    except Exception as e:
        print(f"Issue parsing error: {e}")
        return []
