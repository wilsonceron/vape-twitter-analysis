#!/usr/bin/python3
"""Classify shared links by domain category.

Extracts the first URL from each post, unshortens short links,
resolves the domain and classifies it against external domain
lists (media, social networks, shopping, advertising, games,
vaping, questionable, reliable sources, drugs, others).

The domain lists are NOT included in this repository: they derive
from third-party blocklists (SquidGuard-style) and curated sources,
excluded for licensing and size reasons. Point
``--domain-lists`` (or the ``DOMAIN_LISTS_DIR`` environment
variable) at a local folder with the same relative layout, e.g.
``Media/news.csv``, ``Health/vaping.csv``. Missing lists are
treated as empty and reported.
"""

import argparse
import os
import re
import sys

import requests
import urllib3
from argparse import RawTextHelpFormatter
from csv import reader
from tld import get_tld

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def create_csv(filename):
	"""Load a domain list CSV into a list of domains."""
	if not os.path.exists(filename):
		print("Missing domain list (treated as empty): " + filename)
		return []

	my_list=[]
	with open(filename) as csv_file:
		csv_reader = reader(csv_file, delimiter=',')
		for row in csv_reader:	
			r	=	get_domain(row[0])
			if r:
				if r.get("sub") and r.get("sub") !="www":
					my_list.append(r.get("subdomain"))
				else:
					my_list.append(r.get("domain"))

	return my_list


def get_domain(url):
	"""Extract subdomain and registrable domain from a URL."""

	url	=	str(url).lower()
	if (not url.startswith('http')):
		url= "http://"+url
	try:
		res = get_tld(url, as_object=True)
		if res.subdomain and res.subdomain !="www":
			return {"sub":True, "subdomain":res.subdomain+"."+res.fld, "domain":res.fld}
		else:
			return {"sub":False, "domain":res.fld}
	except Exception as e:
		pass
	
	return {}



# Domain lists, populated by load_domain_lists() in main().
corona = gamble = low_EN = low_PT = []
media_EN = media_PT = news = radiotv = webradio = webtv = []
socialnet = shopping = adv = games = vape = drugs = []
astronomy = chemistry = education = government = journals = []


def load_domain_lists(base_dir):
	"""Load every domain category list from ``base_dir``.

	Args:
		base_dir (str): Folder holding the category CSVs in subfolders
			(``Questionable/``, ``Media/``, ``Health/`` and so on).
			The lists themselves are external and not redistributed.
	"""
	global corona, gamble, low_EN, low_PT
	global media_EN, media_PT, news, radiotv, webradio, webtv
	global socialnet, shopping, adv, games, vape, drugs
	global astronomy, chemistry, education, government, journals

	def load(*parts):
		return create_csv(os.path.join(base_dir, *parts))

	corona = load('Questionable', 'corona_misinformation.csv')
	gamble = load('Questionable', 'gamble.csv')
	low_EN = load('Questionable', 'low_EN.csv')
	low_PT = load('Questionable', 'low_PT.csv')
	media_EN = load('Media', 'media_EN.csv')
	media_PT = load('Media', 'media_PT.csv')
	news = load('Media', 'news.csv')
	radiotv = load('Media', 'radiotv.csv')
	webradio = load('Media', 'webradio.csv')
	webtv = load('Media', 'webtv.csv')
	socialnet = load('Social_Networks', 'socialnet.csv')
	shopping = load('shopping', 'shopping.csv')
	adv = load('adv', 'adv.csv')
	astronomy = load('Reliable_Source', 'astronomy.csv')
	chemistry = load('Reliable_Source', 'chemistry.csv')
	education = load('Reliable_Source', 'education.csv')
	government = load('Reliable_Source', 'government.csv')
	journals = load('Reliable_Source', 'journals.csv')
	drugs = load('Health', 'drugs.csv')
	vape = load('Health', 'vaping.csv')
	games = load('Games', 'games.csv')

	print("Media:           {}\t sites".format(
		len(media_EN) + len(media_PT) + len(news) + len(radiotv)
		+ len(webradio) + len(webtv)))
	print("Social networks: {}\t sites".format(len(socialnet)))
	print("Misinformation:  {}\t sites".format(
		len(corona) + len(gamble) + len(low_EN) + len(low_PT)))
	print("High Quality:    {}\t sites".format(
		len(astronomy) + len(chemistry) + len(education)
		+ len(government) + len(journals)))
	print("Drugs:           {}\t sites".format(len(drugs)))
	print("Vape:            {}\t sites".format(len(vape)))
	print("shopping:        {}\t sites".format(len(shopping)))
	print("adv:             {}\t sites".format(len(adv)))
	print("Games:           {}\t sites".format(len(games)))


def	readOptions():
	"""Parse input, output and domain-list folder arguments."""

	status = False

	parser = argparse.ArgumentParser(description = "Basic Usage",formatter_class=RawTextHelpFormatter)
	parser.add_argument("-i"	,	"--input"		, help = "CSV input File"		, required = True	, default = "")
	parser.add_argument("-o"	,	"--output"		, help = "Output file name"		, required = True	, default = "")
	parser.add_argument("--domain-lists", help = "Folder with external domain list CSVs (not included)", default = os.environ.get("DOMAIN_LISTS_DIR", "data/domain_classes"))

	argument = parser.parse_args()

	if argument.input and argument.output:
		status = True

	if not status:
		print("Maybe you want to use -h for help")
		status = False 

	return {"success":status, "input":argument.input,"output":argument.output,"domain_lists":argument.domain_lists}


def unshorten(url):
	"""Resolve a short URL by following redirects (best effort)."""
	if len(url)>25:
		return url
	headers = {
		'User-Agent': 'Mozilla/5.0 (Windows NT 6.0; WOW64; rv:24.0) Gecko/20100101 Firefox/24.0',
		'ACCEPT' : 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
		'ACCEPT-ENCODING' : 'gzip, deflate, br',
		'ACCEPT-LANGUAGE' : 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
		'REFERER' : 'https://www.google.com/'
	}
	for attempt in range(3):
		try:
			request =	requests.get(url, headers=headers, verify=False) 
			s		=	request.status_code	
			if  s	== 200:
				url	=	request.url
				return url
		except Exception as e:
			print(e)
			continue

	return url

def save_dict(my_dict,filename):
	"""Save a domain frequency dict as CSV."""
	f	=	open(filename+"_domains.csv","w")
	f.write("Domain,Score\n")
	for key, value in my_dict.items():	
		f.write(str(key)+","+str(value)+"\n")

	f.close()

	

def save_dict_class(my_dict,filename):
	"""Save classified domain frequencies and class shares."""
	
	domain_dict	=	{}
	f			=	open(filename+"_domains.csv","w")
	f.write("Domain,Score,Type,Class\n")

	i			=	1
	tops_domain	=	{}
	for key, value in my_dict.items():	
		r	=	classifier_url(key)
		f.write(str(key)+","+str(value)+","+r.get("url_type")+","+r.get("url_class")+"\n")
		if (i<=100):
			tops_domain	=	update_dict(tops_domain,r.get("url_class"),value)	
		i+=1
	f.close()


	s	=	sum(tops_domain.values())
	f	=	open(filename+"_domains_stats.csv","w")
	for k, v in tops_domain.items():
		pct = v * 100.0 / s
		print(k+ "\t\t\t" +str(round(pct,2)))
		f.write(k+","+str(round(pct,2))+"%\n")
	f.close()

	
	
def update_dict(my_dict, k, v): 
	"""Add ``v`` to ``my_dict[k]``, creating the key if needed."""
	if k in my_dict.keys(): 
		my_dict[k]	=	my_dict.get(k)+v
	else: 
		my_dict[k]		=	v

	return my_dict	



def get_Questionable(url):
	"""Check the domain against the Questionable lists."""

	
	url_class	=	"Questionable"
	url_type	=	""
	success		=	False
	

	if	url in corona:
		url_type	=	"Corona Misinformation" 
		success		=	True

	elif	url in gamble:
		url_type	=	"Gamble" 
		success		=	True

	elif	url in low_EN:
		url_type	=	"English questionable site" 
		success		=	True

	elif	url in low_PT:
		url_type	=	"Portuguse questionable site" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}



def get_media(url):
	"""Check the domain against the media lists."""

	
	url_class	=	"Media"
	url_type	=	""
	success		=	False
	


	if	url in news:
		url_type	=	"News Media" 
		success		=	True

	elif	url in radiotv:
		url_type	=	"RadioTV Media" 
		success		=	True

	elif	url in webradio:
		url_type	=	"Webradio Media" 
		success		=	True

	elif	url in webtv:
		url_type	=	"Webtv Media" 
		success		=	True

	elif	url in media_EN:
		url_type	=	"English Media" 
		success		=	True


	elif	url in media_PT:
		url_type	=	"Portuguese Media" 
		success		=	True
	else:
		success		=	False




	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}



def get_shopping(url):
	"""Check the domain against the shopping lists."""
	url_class	=	"Shopping"
	url_type	=	""
	success		=	False

	if	url in shopping:
		url_type	=	"Shopping" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}


def get_games(url):
	"""Check the domain against the games lists."""
	url_class	=	"Games"
	url_type	=	""
	success		=	False

	if	url in games:
		url_type	=	"Games" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}

def get_adv(url):
	"""Check the domain against the adv lists."""
	url_class	=	"Advertising"
	url_type	=	""
	success		=	False

	if	url in adv:
		url_type	=	"Advertising" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}


def get_socialnet(url):
	"""Check the domain against the socialnet lists."""
	url_class	=	"Social Networks"
	url_type	=	""
	success		=	False

	if	url in socialnet:
		url_type	=	"Social Networks" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}
	

def get_vaping(url):
	"""Check the domain against the vaping lists."""
	url_class	=	"Vaping"
	url_type	=	""
	success		=	False

	if	url in vape:
		url_type	=	"Vaping" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}


def get_reliable_source(url):
	"""Check the domain against the reliable_source lists."""

	
	url_class	=	"Reliable Source"
	url_type	=	""
	success		=	False
	
	if	url in astronomy:
		url_type	=	"Astronomy" 
		success		=	True

	elif	url in chemistry:
		url_type	=	"Chemistry" 
		success		=	True

	elif	url in education:
		url_type	=	"Education" 
		success		=	True

	elif	url in government:
		url_type	=	"Government" 
		success		=	True

	elif	url in journals:
		url_type	=	"Journals" 
		success		=	True		
	else:
		success		=	False


	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}
	

def get_drugs(url):
	"""Check the domain against the drugs lists."""

	
	url_class	=	"Drugs"
	url_type	=	""
	success		=	False

	if	url in drugs:
		url_type	=	"Drugs" 
		success		=	True
	else:
		success		=	False

	return {"Success":success	,	"url_type":url_type	, "url_class":url_class}




def classifier_url(url):
	"""Classify a domain into a category and type, in priority order."""

	r	=	get_vaping(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}	
		
	r	=	get_Questionable(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}

	r	=	get_reliable_source(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}

	r	=	get_drugs(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}

	r	=	get_socialnet(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}

	r	=	get_games(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}


	r	=	get_shopping(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}
		
	r	=	get_adv(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}		


	r	=	get_media(url)
	if r.get("Success"):
		return  {"Success":True	,	"url_type":r.get("url_type")	, "url_class":r.get("url_class")}

	return  {"Success":False	,	"url_type":""	, "url_class":"Others"}
	
	
def extrair_urls(texto):
    """Extract http/https URLs from a post text."""
    # Padrão regex para capturar URLs que começam com http, https ou www
    regex_urls = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    
    # Buscando todas as ocorrências do padrão no texto fornecido
    urls_encontradas = re.findall(regex_urls, texto)
    
    # Retorna a lista de URLs encontradas
    return urls_encontradas	
	
	
def main(argv):
	"""Classify the first URL of each post in the input CSV."""

	result	=	readOptions()

	if	not result.get("success"):
		exit(1)

	inputfile	=	result.get("input")
	outputfile	=	result.get("output")
	load_domain_lists(result.get("domain_lists"))


	with open(inputfile, 'r') as read_obj:
		csv_reader = reader(read_obj, delimiter=",")
		next(csv_reader, None) 
		data = list(csv_reader)

	total_url	=	len(data)

	score		=	[]  
	url_dict	=	{}
	others_dict	=	{}

	f	=	open(outputfile+"_with_class.csv","w")
	f.write("id,created_at,url,expanded_url,domain,type,class\n")
	for i in range(0,total_url):
		print(str(i)+"/"+str(total_url))
		try:
			post_id			=	data[i][5]
			created_at		=	data[i][0]	
			url				=	extrair_urls(data[i][6])
			if len(url)>0:
				url=url[0]
				url				=	unshorten(url)
				expanded_url	=	url
				domain          =   get_domain(url).get("domain")
				url_class	=	classifier_url(domain)
				#print(domain,url_class)
				url_dict	=	update_dict(url_dict, domain, 1 )
				f.write('"'+post_id+'","'+created_at+'","'+url+'","'+expanded_url+'","'+domain+'","'+url_class.get("url_type")+'","'+url_class.get("url_class")+'"\n')
				if url_class.get("url_class")=="Others":
					#print("dominio nao encontrado")
					others_dict	=	update_dict(others_dict, domain, 1 )
		except Exception as e:
			print(e)
			exit(1)

			
	f.close()
	url_dict = dict(sorted(url_dict.items(), key=lambda x: x[1], reverse=True))
	save_dict_class(url_dict,outputfile)
	save_dict(others_dict,outputfile+"_others")

	
if __name__ == "__main__":
	main(sys.argv[1:])

