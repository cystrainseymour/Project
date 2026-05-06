import sys
import requests
import json

API = "https://en.wiktionary.org/w/api.php?action=query"

def query(title, headers):
    attrs = ["gcmtitle=" + title, "gcmprop=title|type", "generator=categorymembers", "gcmtype=page", "gcmlimit=max", "format=json", "maxlag=60", "gcmcontinue"]
    
    r = requests.get("&".join([API] + attrs), headers = headers)
    content = str(r.content).replace("\'", "\"")[2:-1]
    
    to_r = {}
    
    try:
        to_r = json.loads(content)["query"]["pages"]
        
    except:
        print(r.content)
        cont = input("continue?")
        if cont.lower().strip()[0] != "y":
            exit()
    
    return to_r
    
def parse_query(q):
    entries = set()
    members = q
    
    for key, entry in members.items():
        entries.add(entry["title"])
            
    return entries
    
def output(data, path):
    outp = open(path, "a", encoding = "utf-8")
    for i in data:
        outp.write(i)
        outp.write("\n")
    outp.close()
    
def scrape_wiktionary(pages, paths, headers):
    data = []

    for title in pages:
        entries = set()
        
        q = query(title, headers)
        pgs = set()
        try:
            pgs = parse_query(q)
        except Exception as e:
            print(e)
            print(q)
        entries = entries | pgs
        
        data.append(entries)
        
    for i in range(len(data)):
        output(data[i], paths[i])
        
def get_headers(path):
    inp = open(path, "r")
    headers = json.loads(inp.read())
    
    return headers
    
def main():
    args = sys.argv[1:]
    
    pages = []
    paths = []
    headers = []
    
    reading = pages
    i = 0
    
    while i < len(args):
        if args[i] == "-i":
            reading = pages
        elif args[i] == "-o":
            reading = paths
        elif args[i] == "-h":
            reading = headers
        else:
            reading.append(args[i])
        i += 1
        
    if not len(paths):
        paths.append("./output.txt")
        
    if(not len(pages)):
        print("No input provided")
        exit()
        
    if(len(paths) == 1):
        paths = [paths[0] for i in pages]
        
    if(len(pages) != len(paths)):
        print("Size of input pages is not equal to size of output paths")
        exit()
        
    if(len(headers) != 1):
        print("Improper number of headers")
        exit()
        
    
    h = get_headers(headers[0])
    
    scrape_wiktionary(pages, paths, h)
    
if __name__ == '__main__':
    main()