import os
import requests
import openpyxl
import zipfile
import concurrent.futures
import re
from pypdf import PdfWriter
from analiz_cite import get_article_data, parse_issue_links

def process_issue_full(issue_url):
    """Parses issue and returns list of article data objects using threading for speed"""
    links = parse_issue_links(issue_url)
    if not links:
        return []
        
    articles = []
    # Use ThreadPoolExecutor to fetch data in parallel (max 10 threads)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_url = {executor.submit(get_article_data, url): url for url in links}
        for future in concurrent.futures.as_completed(future_to_url):
            try:
                data = future.result()
                if data:
                    articles.append(data)
            except Exception:
                pass
    
    # Sort articles to maintain original order if possible (based on links order)
    link_order = {url: i for i, url in enumerate(links)}
    articles.sort(key=lambda x: link_order.get(x['url'], 999))
    return articles

def create_excel_report(articles, filename="articles_report.xlsx"):
    os.makedirs("excel", exist_ok=True)
    path = os.path.join("excel", filename)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Publications"
    
    headers = ["ID", "Authors", "Title", "Issue", "URL", "PDF Link"]
    ws.append(headers)
    
    for i, art in enumerate(articles, 1):
        ws.append([i, ", ".join(art['authors']), art['title'], art['issue'], art['url'], art['pdf_download_url'] or art['pdf_url']])
        
    wb.save(path)
    return path

def download_one_pdf(idx, url, folder):
    if not url: return None
    try:
        r = requests.get(url, timeout=30)
        t_path = os.path.join(folder, f"temp_{idx}.pdf")
        with open(t_path, 'wb') as f:
            f.write(r.content)
        return t_path
    except:
        return None

def merge_article_pdfs(articles, output_name="merged_issue.pdf"):
    os.makedirs("File", exist_ok=True)
    
    # Download PDFs in parallel
    temp_paths = []
    urls_to_download = [(i, a.get('pdf_download_url') or a.get('pdf_url')) for i, a in enumerate(articles)]
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(download_one_pdf, i, url, "File") for i, url in urls_to_download]
        for future in concurrent.futures.as_completed(futures):
            res = future.result()
            if res:
                temp_paths.append(res)
    
    # Sort temp paths to maintain order
    temp_paths.sort(key=lambda x: int(re.search(r'temp_(\d+)', x).group(1)) if re.search(r'temp_(\d+)', x) else 0)

    writer = PdfWriter()
    for p in temp_paths:
        try:
            writer.append(p)
        except:
            pass
            
    if len(writer.pages) > 0:
        out_path = os.path.join("File", output_name)
        with open(out_path, "wb") as f:
            writer.write(f)
        # Cleanup
        for p in temp_paths:
            try: os.remove(p)
            except: pass
        return out_path
    return None

import re # Needed for the sort logic above

def archive_files(file_list, zip_name="certificates_archive.zip"):
    os.makedirs("File", exist_ok=True)
    path = os.path.join("File", zip_name)
    with zipfile.ZipFile(path, 'w') as z:
        for f in file_list:
            if os.path.exists(f):
                z.write(f, os.path.basename(f))
    return path
