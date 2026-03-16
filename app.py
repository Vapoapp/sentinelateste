
import threading
import time
import requests
from bs4 import BeautifulSoup
from flask import Flask, jsonify, render_template

FETCH_INTERVAL_SECONDS = 120

PORTOS = [
    ("rio","Rio de Janeiro","https://silog.portosrio.gov.br/silog/pesquisa.aspx?WCI=relPrePautaSimplificado&Mv=Link&sqlCodDominio=1&sqlFLG_PUBLICO_EXTERNO=1"),
    ("niteroi","Niterói","https://silog.portosrio.gov.br/silog/pesquisa.aspx?WCI=relPrePautaSimplificado&Mv=Link&sqlCodDominio=2&sqlFLG_PUBLICO_EXTERNO=1"),
    ("itaguai","Itaguaí","https://silog.portosrio.gov.br/silog/pesquisa.aspx?WCI=relPrePautaSimplificado&Mv=Link&sqlCodDominio=3&sqlFLG_PUBLICO_EXTERNO=1"),
    ("angra","Angra dos Reis","https://silog.portosrio.gov.br/silog/pesquisa.aspx?WCI=relPrePautaSimplificado&Mv=Link&sqlCodDominio=4&sqlFLG_PUBLICO_EXTERNO=1")
]

cache = {}

def parse(html):
    soup = BeautifulSoup(html,"html.parser")
    vessels=[]
    for r in soup.select("table tr"):
        t=r.find_all("td")
        if len(t)>=7:
            vessels.append({
                "inicio":t[0].get_text(strip=True),
                "imo":t[1].get_text(strip=True),
                "navio":t[2].get_text(strip=True),
                "tipo":t[3].get_text(strip=True),
                "de":t[4].get_text(strip=True),
                "para":t[5].get_text(strip=True),
                "agente":t[6].get_text(strip=True)
            })
    return vessels

def worker():
    global cache
    while True:
        newdata={}
        for pid,nome,url in PORTOS:
            try:
                r=requests.get(url,timeout=20)
                vessels=parse(r.text)
                newdata[pid]=vessels
            except Exception:
                newdata[pid]=[]
        cache=newdata
        time.sleep(FETCH_INTERVAL_SECONDS)

app=Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/pauta")
def pauta():
    return jsonify(cache)

if __name__=="__main__":
    threading.Thread(target=worker,daemon=True).start()
    app.run(host="0.0.0.0",port=5000)
