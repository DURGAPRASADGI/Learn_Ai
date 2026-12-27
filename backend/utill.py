from pypdf import PdfReader
import requests
from bs4 import BeautifulSoup

def read_pdf(file):
    reader=PdfReader(file.file)
    extract_text=""
    for pages in reader.pages:
        extract_text=extract_text+pages.extract_text()
    return extract_text

def chunk(fileContent):
    chunk=25
    chunk_data=[]
    for index in range(0,len(fileContent),chunk):
        data=fileContent[index:(index+chunk)]
        chunk_data.append(data)
    return chunk_data

def scarp_web(url):
    response=requests.get(url=url)
    #return BeautifulSoup(response.text,"html.parser")
    return response.json()