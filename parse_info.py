import sys
import json
import mwparserfromhell
import datetime

ETYM_CODES = [r'bor', r'det', r'der', r'ety', r'translit']
EXCLUDE = ['Georgian terms with IPA pronunciation', 'Pages with 1 entry', 'Pages with entries', 'Georgian links with redundant wikilinks', 
            'Georgian links with redundant alt parameters', 'Georgian terms derived from Arabic', 'Georgian terms borrowed from Arabic', 
            'Pages with 2 entries', 'Georgian terms with collocations']

def transcript(text):
    letters = []
    try:
        letters = [int(i, 16) for i in text.strip().strip("\\u").split("\\u")]
    except:
        letters = [int(i, 16) for i in text.strip().strip("\\\\u").split("\\\\u")]
    
    ret = "".join([chr(i) for i in letters])
    return ret
    
def clean_category(cat):
    ret = cat.strip()
    
    terms = ["Category:", "Georgian ", "terms "]
    i = 0
    while i < len(terms):
        found = cat.find(terms[i])
        if found > -1 and len(ret) > len(terms[i]):
            ret = cat[cat.find(terms[i]) + len(terms[i]):]
        i += 1
    return ret

def parse_categories(categories, exclude = EXCLUDE):
    to_r = set()
    for category in categories:
        name = category["title"]
        if not category in exclude:
            to_r.add(clean_category(name))
    return list(to_r)
    
def parse_langs(mw):
    included = []
    templates = []
    
    i = 0
    while i < len(ETYM_CODES) and not len(templates):
        #templates = mw.filter_templates(matches = r'{{' + possible[i] + r'*' + lg + r'|\\u*}}')
        templates += mw.filter_templates(matches = lambda s : \
            type(s) == mwparserfromhell.nodes.Template \
            and s.name.matches(ETYM_CODES[i])
            )
        i += 1
        
    for template in templates:
        included += [str(j) for j in template.params if len(j.value) <= 3 and not j in ["ka", "oge", "mge", "ar"]] # exclude Georgian, Arabic
    
    return included
    
def parse_parts_of_speech(categories, mw):
    ret_cats = []
    pos_strs = ["adjective", "noun", "verb", "nominal", "position", "name", "particle", "interjection"]
    ret = set()
    for pos in pos_strs:
        for cat in categories:
            if pos in cat.lower():
                ret.add(clean_category(cat))
            else:
                ret_cats.append(cat)
                
    
    return list(ret), ret_cats
    
def manual_etymology(template, title, memory):
    print(template)
    print(title)
    lang = str(input("What should the language be?"))
    word = str(input("What should the etymon be?"))
    if len(word):
        inp = input("Transcribe?")
        if "y" in inp:
            word = transcript(word)
    
    memory[title] = (lang, word)
    
    return lang, word, memory
    
def get_origin(mw, title, memory = {}):
    
    templates = []
    
    i = 0
    while i < len(ETYM_CODES):
        #templates = mw.filter_templates(matches = r'{{' + possible[i] + r'*' + lg + r'|\\u*}}')
        templates += mw.filter_templates(matches = lambda s : \
            type(s) == mwparserfromhell.nodes.Template \
            and s.name.matches(ETYM_CODES[i]) \
            and 'ar' in s.params
            )
        i += 1
        
    if not len(templates):
        if title in memory.keys():
            return memory[title][0], memory[title][1], memory
        else:
            ret = manual_etymology("", title, memory)
            lang, word, memory = ret
            memory[title] = (lang, word)
            return ret
        
    template = templates[0]
    if len(templates) > 1:
        if title in memory.keys():
            return memory[title][0], memory[title][1], memory
        else:
            print("\n".join([f'{str(i)}: {str(templates[i])}' for i in range(len(templates))]))
            inp = input("Which etymology do you want to use?")
            if inp[:3] == 'alt' or inp[:3] == 'man':
                ret = manual_etymology("", title, memory)
                lang, word, memory = ret
                memory[title] = (lang, word)
                return lang, word, memory
            template = templates[int(inp)]
    
    my_str = str(template).strip("}").strip("{")
    my_str_spl = my_str.split("|")
        
    word = ""
    lang = ""
    try:
        cand_w = [i for i in my_str_spl if '\\u' in i and not "tr=" in i]
        cand_l = [my_str_spl[i] for i in range(len(my_str_spl)-1) if '\\u' in my_str_spl [i+1] and not "tr=" in my_str_spl [i+1]]
        if len(cand_w) == len(cand_l) == 1:
            word = transcript(cand_w[0])
            lang = cand_l[0]
        else:
            raise ValueError
    except Exception as e:
        print(e)
        try:
            word = transcript(my_str_spl[-2])
            lang = my_str_spl[-3]
        except Exception as e:
            print(e)
            ret = manual_etymology(template, title, memory)
            print(word)
            return ret
    
    return lang, word, memory
    
def get_history(categories, mw):
    if clean_category("Category:Georgian terms derived from Old Georgian") in categories or "oge" in mw:
        return True, True
    if clean_category("Category:Georgian terms derived from Middle Georgian") in categories or "mge" in mw:
        return True, False
    return False, False
    
def get_ext_links(extlinks):
    to_r = []
    for entry in extlinks:
        to_r.append(str(entry["*"]))
        
    return to_r
    
def is_lemma(categories):
    for cat in categories:
        if "lemma" in cat:
            return True
    return False
    
def export_json(exp, name):
    f_name = name + ".json"
    outp = open(f_name, "w", encoding = 'utf-8')
    json.dump(exp, fp = outp, indent = '\t')

def parse_info(data, exclude_cats = EXCLUDE, memory = {}):
    
    exclude_cats = [i.clean_category() for i in exclude_cats]
    
    to_r = {}
    
    
    for title, entry in data.items():
        #print(entry["revisions"], type(entry["revisions"]))
        
        sources = []
        try:
            sources = get_ext_links(entry["extlinks"])
        except:
            pass
        
        title = transcript(title)
        categories = []
        
        try:
            categories = parse_categories(entry["categories"])
        except:
            pass
        
        mw = mwparserfromhell.parse(entry["revisions"][0]["slots"]["main"]["*"])
        
        origin_lg, origin_word, memory = get_origin(mw, title, memory)
        langs = parse_langs(mw)
        history = "Unknown"
        if len(categories):
            old_geo, mid_geo = get_history(categories, mw)
            history = "Since Middle Georgian"
            if old_geo:
                history = "From Old Georgian"
            elif mid_geo:
                history = "From Middle Georgian"
        
        try:
            categories.remove(clean_category("Category:Georgian terms derived from Old Georgian"))
        except:
            pass
        try:
            categories.remove(clean_category("Category:Georgian terms derived from Middle Georgian"))
        except:
            pass
            
        pos, categories = parse_parts_of_speech(categories, mw)
        
        is_l = "Unknown"
        if len(categories):
            is_l = "Yes" if is_lemma(categories) else "No"
        
        to_r[title] = {"Origin Lang": origin_lg, "Origin Word": origin_word, "Other Languages": langs, "History": history, "PoS": pos, "Lemma?": is_l, "Other Categories": categories,"Sources": sources}
            
    if len(memory.keys()):
        try:
            export_json(memory, datetime.datetime.now().strftime("./mem_%m-%d-%S"))
        except:
            pass
    
    return to_r
    
def get_data(path):
    inp = open(path, "r", encoding = "utf-8")
    return json.loads(inp.read())
    
def export(path, data):
    export_json(data, path)
    
    outp = open(path + ".csv", "w", encoding = "utf-8")
    
    titles = ["Form"] + list(next(iter(data.values())).keys())
    outp.write(",".join(titles))
    for form, entry in data.items():
        outp.write("\n")
        exp = ["" for i in range(len(titles))]
        exp[0] = form
        for field, d in entry.items():
            pos = titles.index(field)
            if type(d) == list or type(d) == tuple:
                d = "|".join(list(d))
            exp[pos] = d
        outp.write(",".join(exp))
        
    outp.close()

def main():
    args = sys.argv[1:]
    
    inp_files = []
    paths = []
    exclude = []
    memory = []
    
    i = 0
    
    while i < len(args):
        if args[i] == "-i":
            reading = inp_files
        elif args[i] == "-o":
            reading = paths
        elif args[i] == "-e" or args[i] == "-c":
            reading = exclude
        elif args[i] == "-m":
            reading = memory
        else:
            reading.append(args[i])
        i += 1
        
    if(not len(paths)):
        paths.append("./output")
        
    if(not len(inp_files)):
        print("No input provided")
        exit()
        
    if(len(inp_files) != len(paths)):
        print("Size of input files is not equal to size of output paths")
        exit()
        
    if(not len(memory)):
        for i in range(len(inp_files)):
            inp = get_data(inp_files[i])
            data = parse_info(inp, exclude)
            export(paths[i], data)
    else:
        for i in range(len(inp_files)):
            mem = get_data(memory[i])
            inp = get_data(inp_files[i])
            data = parse_info(inp, exclude, mem)
            export(paths[i], data)
    
if __name__ == "__main__":
    main()