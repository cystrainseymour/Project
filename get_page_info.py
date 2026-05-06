import sys
import json
import mwparserfromhell
import requests

API = "https://en.wiktionary.org/w/api.php?action=query"
API_PROPS = ["categories", "categoryinfo", "contributors", "deletedrevisions", "duplicatefiles", "extlinks", \
                "extracts", "fileusage", "globalusage", "imageinfo", "images", "info", "iwlinks", "langlinks", \
                "links", "linkshere", "mmcontent", "pageimages", "pageprops", "pageterms", "pageviews", "redirects", \
                "revisions", "stashimageinfo", "templates", "transcludedin", "transcodestatus", "videoinfo", \
                "wbentityusage"]
                
DEFAULT = ["categories", "extlinks", "langlinks", "etymology"]

def mw_extract_info(content, cats = []):
    parsed = mwparserfromhell.parse(content)
    to_r = {}
    
    for cat in cats:
        section = parsed.get_sections(matches = cat, levels = [3])[0]
        to_r[cat] = [str(line).strip() for line in section.ifilter_lines(matches=r"\n")]
        
    return to_r

def get_info(titles, cats = DEFAULT, options = [], headers = {}, step_size = 1):
    api_cats = [i for i in cats if i in API_PROPS]
    else_cats = [i for i in cats if not i in api_cats]
    
    to_r = {}
    content_dict = {}
    
    if(len(else_cats)):
        api_cats.append("revisions")
        options.append("rvprop=content")
        options.append("rvslots=main")
        
    #print(api_cats)
    #print(options)
    
    if step_size <= 0:
        step_size = len(titles)
    
    attrs_base = ["format=json", "maxlag=60", "prop=" + "|".join(api_cats)] + options
    
    for i in range(0, len(titles) + step_size, step_size):
        start = i
        end = i + step_size
        if end >= len(titles):
            end = len(titles) - 1
    
        attrs = ["titles=" + "|".join(titles[start:end])] + attrs_base
        query = "&".join([API] + attrs)
        #print(titles)
        #print("|".join(titles))
        #print(query)
        #exit()
        
        r = requests.get(query, headers = headers)
        content = str(r.content).replace("\'", "\"")[2:-1]
    
        try:
            content = json.loads(content)["query"]["pages"]
            
        except Exception as e:
            print(e)
            print("\n")
            print(content)
            cont = input("continue?")
            #print(json.loads(json.loads(r.content)["query"]["pages"].replace("\'", "\"")))
            if cont.lower().strip()[0] != "y":
                exit()
                
        '''file = open("log.txt", "a", encoding = "utf-8")
        json.dump(content, fp = file)
        file.close()
        print(type(content))'''
        
        try:
            for key, entry in content.items():
                props = {}
                for prop in entry:
                    if prop in api_cats:
                        try:
                            props[prop] = entry[prop]["title"]
                        except:
                            props[prop] = entry[prop]
                    elif prop == "revisions":
                        content_dict[entry["title"]] = entry["revisions"]["slots"]["main"]["*"]
                to_r[entry["title"]] = props
        except Exception as e:
            print(e)
            print("\n")
            print(content)
            cont = input("continue?")
            #print(json.loads(json.loads(r.content)["query"]["pages"].replace("\'", "\"")))
            if cont.lower().strip()[0] != "y":
                exit()
        
    try:
        if(len(else_cats)):
            for key, content in page[title]:
                to_r[key] = mw_extract_info(content, else_cats)
    except:
        print(content_dict)
            
    return to_r
    
def get_titles(page):
    inp = open(page, "r", encoding = "utf-8")
        
    return [line.strip() for line in inp.read().split()]
        
def get_headers(path):
    inp = open(path, "r")
    headers = json.loads(inp.read())
    
    return headers
    
def export(path, data):
    outp = open(path, "a", encoding = "utf-8")
    json.dump(data, fp = outp, indent = "\t")

def main():
    args = sys.argv[1:]
    
    pages = []
    paths = []
    cats = []
    options = []
    headers = []
    nums = []
    
    i = 0
    
    while i < len(args):
        if args[i] == "-i":
            reading = pages
        elif args[i] == "-o":
            reading = paths
        elif args[i] == "-c":
            reading = cats
        elif args[i] == "-h":
            reading = headers
        elif args[i] == "-e":
            reading = options
        elif args[i] == "-n" or args[i] == "-s":
            reading = nums
        else:
            reading.append(args[i])
        i += 1
        
    if(not len(paths)):
        paths.append("./output.txt")
        
    if(not len(pages)):
        print("No input provided")
        exit()
        
    if(len(pages) != len(paths)):
        print("Size of input pages is not equal to size of output paths")
        exit()
        
    if(not len(cats)):
        cats = DEFAULT
        
    if(len(headers) != 1):
        print("Improper number of headers")
        exit()
        
    if(len(nums) > 1):
        print("Improper number of step sizes")
        exit()
        
    if(not len(nums)):
        nums.append(0)
    
    headers = get_headers(headers[0])
        
    for i in range(len(pages)):
        titles = get_titles(pages[i])
        data = get_info(titles, cats, options, headers, int(nums[0]))
        export(paths[i], data)
    
if __name__ == "__main__":
    main()