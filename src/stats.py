#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exploratory text statistics for the post corpus.

Hashtag counts, lexical diversity, mean words per post, top-25
word frequencies, word cloud and correlation between frequent
words, over preprocessed posts. Confirmed by the author as used
in the PUC study.
"""
import operator
import re
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sys
import nltk
from nltk.probability import FreqDist

import argparse
from collections import Counter
from csv import reader
from argparse import RawTextHelpFormatter

import seaborn as sns
from wordcloud import WordCloud,ImageColorGenerator


from pre_processor import pre_processor

###################################################################### 

#https://ourcodingclub.github.io/tutorials/topic-modelling-python/




def	readOptions():
	"""Parse input, output and language arguments."""

	status = False

	parser = argparse.ArgumentParser(description = "Basic Usage",formatter_class=RawTextHelpFormatter)
	parser.add_argument("-i"	,	"--input"		, help = "CSV input File"				,	required = True		, default = "")
	parser.add_argument("-o"	,	"--output"		, help = "Output file name"				,	required = True		, default = "")
	parser.add_argument("-l"	,	"--language"	, help = "language of tweets: pt,es"	,	required = True		, default = "")	

	argument = parser.parse_args()


	if argument.input and argument.output and argument.language in ["pt", "es","en"]:
		status = True

	if not status:
		print("Maybe you want to use -h for help")
		status = False 

	return {"success":status, "input":argument.input, "output":argument.output, "language":argument.language}


def generate_wordcloud(path, d, filename, min_words=0.0):
	"""Save a word cloud from a frequency dict."""

	#remove zeros
	dictionary = {key:val for key, val in d.items() if val > min_words}

	if dictionary:
		word_cloud = WordCloud(width = 1920, height = 1920, background_color='white', mode="RGBA").generate_from_frequencies(dictionary) #, mask=mask
		fig = plt.figure(figsize=(20,20),facecolor='k', edgecolor='blue', dpi=100)
		plt.imshow(word_cloud)
		plt.axis('off')
		plt.tight_layout(pad=0)
		plt.savefig ( path+'/'+filename+'.png', bbox_inches='tight')
		plt.cla()
		plt.clf()    
		plt.close(fig)

def update_dict(my_dict, k, v): 
	"""Add ``v`` to ``my_dict[k]``, creating the key if needed."""
	if k in my_dict.keys(): 
		my_dict[k]	=	my_dict.get(k)+v
	else: 
		my_dict[k]	=	v

	return my_dict	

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
def check_list(values,tweet_hashtag,top_words):
	"""Append a top-word presence vector for one post."""
	temp = []
	set1 = set(tweet_hashtag) 
	set2 = set(top_words) 
	if set1.intersection(set2):
		for item in top_words:
			if item in tweet_hashtag:
				temp.append(1)
			else:
				temp.append(0)
		values.append(temp)
	return values

def main(argv):
	"""Compute exploratory statistics over the corpus."""

	result	=	readOptions()
	if	not result.get("success"):
		exit(1)

	inputfile		=	result.get("input")
	outputfile		=	result.get("output")
	language		=	result.get("language")	
	
	hashtag_pattern	=	re.compile(r'(#\w*)')
	hashtag_dict	=	{}	
	tweets_hashtags	=	[]
	tweets = []
	words = []

	###################################################################### 
	with open(inputfile, 'r') as read_obj:
		csv_reader = reader(read_obj)
		next(csv_reader, None) 
		data = list(csv_reader)

	for i in range(len(data)):
		try:
			text		=	data[i][0] 
		except:
			pass
		hashtags 	=   re.findall(hashtag_pattern, text)
		if hashtags:
			for h in hashtags:
				if h and (h!="") and (h!=" ") and (len(h)>1):
						update_dict(hashtag_dict, h[1:], 1)	
		
		t = pre_processor(text, stop_words=True, keep_hashtags=True,stem=None, language=language)
		if t:
			tweets.append(t)
			for w in t:
				words.append(w)
	###################################################################### 
	
	word_dict	=	dict(Counter(words))
	generate_wordcloud(".",word_dict, outputfile+"_wordcloud",min_words=2)
	print( "Numero de tweets = %d" % len(tweets)	)
	print( "Numero de palavras = %d" % len(words)	)
	print( "Numero de palavras difrentes = %d" % len(set(words))	)

	print( 'Diversidade lexica= {}.'.format( 1.0*len(set(words))/len(words) )	)

	print( 'Media de palavras por tweet = {}.'.format( 1.0*sum([len(t) for t in tweets])/len(tweets)  )	)

	FreqDist = nltk.FreqDist(words)
	top		=	FreqDist.most_common(len(words))
	max_top	=	25
	print( 'Palavras mais frequentes = '	)
	print( top[:max_top]	)
	fig	= plt.figure(figsize = (8,5))
	plt.gcf().subplots_adjust(bottom=0.4)
	FreqDist.plot(max_top,cumulative=False)
	fig.savefig(outputfile+'_freqDist.png',bbox_inches='tight')
	pd.DataFrame(top, columns=['word', 'count']).to_csv(outputfile+'_words_freq.csv', index=False)	
	save_dict_class(hashtag_dict,outputfile+"_hashtags")

	top_words	=	[i[0] for i in top[:max_top]]	
	print(top_words)
	df			=	pd.DataFrame(columns=top_words) 
	values		=	[]
	for tweet in tweets:
		 values=check_list(values,tweet,top_words)

	df		=	pd.DataFrame(values,columns=top_words)
	import csv
	df.to_csv(outputfile+"_top_words_matrix.csv",quoting=csv.QUOTE_NONNUMERIC,index=False)
	corrleations	=	df.corr()

	fig	= plt.figure(figsize = (8,8))
	plt.gcf().subplots_adjust(bottom=0.4)
	#sns.heatmap(corrleations, cmap='RdBu', vmin=-1, vmax=1, square = True, cbar_kws={'label':'correlation'})
	mask = np.triu(np.ones_like(corrleations, dtype=bool))
	cmap = sns.diverging_palette(230, 20, as_cmap=True)
	# Draw the heatmap with the mask and correct aspect ratio
	sns.heatmap(corrleations, mask=mask, cmap=cmap, vmax=.3, center=0, square=True, linewidths=.5, cbar_kws={"shrink": .5})
	fig.savefig(outputfile+'_correlation.png',bbox_inches='tight')


if __name__ == "__main__":
	main(sys.argv[1:])
