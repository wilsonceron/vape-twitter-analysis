#!/usr/bin/python3
"""Count mentions and hashtags and export interaction edge lists.

Reads the study CSV (user in column 3, text in column 4), counts
mentions and hashtags, and writes user-mention, user-hashtag and
user-retweet edge lists plus frequency tables. This supports the
exploratory hashtag analysis; no interaction network results were
reported in the final text.
"""

import argparse
import operator
import re
import sys

from argparse import RawTextHelpFormatter
from collections import Counter,defaultdict,OrderedDict
from csv import reader



 
def	readOptions():
	"""Parse the input and output arguments."""

	status = False

	parser = argparse.ArgumentParser(description = "Basic Usage",formatter_class=RawTextHelpFormatter)
	parser.add_argument("-i"	,	"--input"		, help = "CSV input File"		, required = True	, default = "")
	parser.add_argument("-o"	,	"--output"		, help = "Output file name"		, required = True	, default = "")

	argument = parser.parse_args()

	if argument.input and argument.output:
		status = True

	if not status:
		print("Maybe you want to use -h for help")
		status = False 

	return {"success":status, "input":argument.input,"output":argument.output}


def sort_dict(d):
	"""Return a dict sorted by descending value."""
	sorted_d = dict( sorted(d.items(), key=operator.itemgetter(1),reverse=True))
	return sorted_d

def save_dict_class(my_dict,filename):
	"""Save a frequency dict as a key,value CSV."""
	my_dict	=	sort_dict(my_dict)
	f		=	open(filename+".csv","w")
	f.write("key,value\n")
	for key, value in my_dict.items():	
		f.write(str(key)+","+str(value)+"\n")

	f.close()
	
	
def update_dict(my_dict, k, v): 
	"""Add ``v`` to ``my_dict[k]``, creating the key if needed."""
	if k in my_dict.keys(): 
		my_dict[k]	=	my_dict.get(k)+v
	else: 
		my_dict[k]		=	v

	return my_dict	

def	save_edge_list(filename,my_list):
	"""Save weighted Source,Target,Weight edges from pairs."""
	d	=	dict(Counter(my_list))
	d	=	sort_dict(d)
	f	=	open(	filename+".csv" , 'w'	)
	f.write("Source,Target,Weight\n")
	for k,v in d.items():
		f.write(k[0]+","+k[1]+","+str(v)+"\n")
	f.close()

def isRetweet(text):
	"""Return True when the text starts a retweet pattern."""
	if re.findall(re.compile(r'RT @(\w+)'), text):
		return True
	else:
		return False

def main(argv):
	"""Extract mentions, hashtags and retweets from the CSV."""

	result			=	readOptions()
	pattern			=	r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
	rt_pattern		=	re.compile(r'RT @(\w+)')
	mention_pattern	=	re.compile(r'(@\w*)')
	hashtag_pattern	=	re.compile(r'(#\w*)')
	
	if	not result.get("success"):
		exit(1)

	inputfile	=	result.get("input")
	outputfile	=	result.get("output")


	#words_set=set(["FRAUDE","FRAUDES"])
	#no_words_set=set(["EVO","BOLIVIA"])
	with open(inputfile, 'r') as read_obj:
		csv_reader = reader(read_obj,delimiter=',')
		next(csv_reader, None) 
		data = list(csv_reader)

	mention_dict	=	{}
	hashtag_dict	=	{}

	user_mentions	=	[]	
	user_retweets	=	[]
	user_hashtags	=	[]

	for i in range(len(data)):
		user		=	data[i][2]
		text		=	data[i][3].lower()
		retweets	=	re.findall(rt_pattern, text)
		if retweets:
			for rt in retweets:
					if rt and (rt!="") and (rt!=" ") and (len(rt)>1):
						user_retweets.append((rt,user))
		else:
			mentions 	=   re.findall(mention_pattern, text)
			if mentions:
				for m in mentions:
					if m and (m!="") and (m!=" ") and (len(m)>1):
							update_dict(mention_dict, m[1:], 1)
							user_mentions.append((user,m[1:]))

		hashtags 	=   re.findall(hashtag_pattern, text)
		if hashtags:
			for h in hashtags:
				if h and (h!="") and (h!=" ") and (len(h)>1):
						update_dict(hashtag_dict, h[1:], 1)	
						user_hashtags.append((user,h[1:]))

	
	save_edge_list(outputfile+"_user_retweets",user_retweets)
	save_edge_list(outputfile+"_user_mentions",user_mentions)
	save_edge_list(outputfile+"_user_hashtags",user_hashtags)	
		
	save_dict_class(mention_dict,outputfile+"_mentions")		
	save_dict_class(hashtag_dict,outputfile+"_hashtags")		


if __name__ == "__main__":
	main(sys.argv[1:])
