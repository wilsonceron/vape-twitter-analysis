#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LSA topic modeling for a single corpus of short posts.

TF-IDF (1-3 grams) plus randomized SVD, as used in the study,
with optional multilingual preprocessing, top terms per topic
saved to text and a KMeans/UMAP cluster plot.
"""

import argparse
import matplotlib.pyplot as plt
import os
import pandas as pd
import sys
import umap.umap_ as umap

from argparse import RawTextHelpFormatter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.utils.extmath import randomized_svd
from sklearn.cluster import KMeans
from io import StringIO

from pre_processor import pre_processor

#install
#sudo pip3 install umap-learn


def	readOptions():
	"""Parse input, output, topics, preprocessing and language."""

	status 		=	False
	preprocess	=	False	

	parser = argparse.ArgumentParser(description = "Basic Usage",formatter_class=RawTextHelpFormatter)
	parser.add_argument("-i"	,	"--input"			,	help = "CSV input File"						,	required = True		, default = "")
	parser.add_argument("-o"	,	"--output"			,	help = "Output file name"					,	required = True		, default = "")
	parser.add_argument("-t"	,	"--topics"			,	help = "number of topics"					,	required = True		, default = 10)
	parser.add_argument("-p"	,	"--preprocess"		,	help = "pre Process Tweets: True or False"	,	required = True		, default = "")	
	parser.add_argument("-l"	,	"--language"		,	help = "language of tweets: en,es,pt"		,	required = True		, default = "")	

	argument = parser.parse_args()


	if argument.input and argument.output:
		status = True 

	if	argument.preprocess=='True' or  argument.preprocess=='true':
		if argument.language in ["en", "es", "pt"]:
			preprocess = True
		else:
			print("You need select a language for preproces a tweet")
			status	=	False	
	else:
			preprocess = False

	if not status:
		print("Maybe you want to use -h for help")
		status = False 

	return {"success":status, "input":argument.input, "output":argument.output, "language":argument.language, "topics":argument.topics, "preprocess":preprocess}
	
def save_topics(path, terms, VT, n_topics, fileName):
	"""Save the top terms of each LSA topic to a text file."""

	f=open(	 path+'/'+fileName+'.txt', 'w'	)
	f.write("Topics informations\n\n")
	f.write("Number of topics: "+str(n_topics)+"\n\n")
	for i, comp in enumerate(VT):
			terms_comp = zip(terms, comp)
			sorted_terms = sorted(terms_comp, key= lambda x:x[1], reverse=True)[:7]
			f.write("\tTopic "+str(i)+": \n")
			for t in sorted_terms:
				f.write('\t\t'+t[0]+'\n')
			f.write("\n")
	f.close()



def save_clusters(path, X, U, Sigma, num_clusters, fileName):
	"""Cluster documents with KMeans and save a UMAP scatter plot."""

	km = KMeans(n_clusters=num_clusters)
	km.fit(X)
	clusters = km.labels_.tolist()

	fig = plt.figure(figsize=(7, 5),facecolor='k', edgecolor='blue', dpi=100)
	plt.axis('off')
	plt.tight_layout(pad=0)
	X_topics=U*Sigma
	embedding = umap.UMAP(n_neighbors=100, min_dist=0.5, random_state=12).fit_transform(X_topics)
	plt.scatter(embedding[:, 0], embedding[:, 1], c = clusters, s = num_clusters )
	plt.savefig ( path+'/'+fileName+'.png', bbox_inches='tight')
	plt.cla()
	plt.clf()    
	plt.close(fig)


def main(argv):
	"""Run TF-IDF + randomized SVD topic modeling on the corpus."""

	result	=	readOptions()
	if	not result.get("success"):
		exit(1)

	inputfile		=	result.get("input")
	outputfile		=	result.get("output")
	n_topics		=	int(result.get("topics")) 

	preprocess		=	result.get("preprocess")
	language		=	result.get("language")

	path			= "./"+outputfile+"_LSA"
	os.makedirs(path, exist_ok = True)

	#with open(inputfile, 'r') as read_obj:
	#	csv_reader = reader(read_obj)
	#	next(csv_reader, None) 
	#	data = list(csv_reader)
	
	# Using readlines()
	file1 = open(inputfile, 'r')
	data = file1.readlines()
	
	n_tweets	=	len(data)	

	document	=	""

	for i in range(n_tweets):
		tweet	=	data[i] #data[i][0]
		print(tweet)
		if preprocess:
			if	tweet:
				tweet	=	pre_processor(tweet, stop_words=True, keep_hashtags=True, stem=None, language=language)	
			if tweet:
				tweet	=	' '.join(map(str, tweet))
		
		if tweet:
			document	+=	tweet+'\n' 



	if n_tweets >1:
		raw_string	=	StringIO(document)

		df_raw		=	pd.read_csv(raw_string, names=['doc'], header=None)
		vectorizer	=	TfidfVectorizer(max_features=10000, max_df = 0.5, use_idf = True, ngram_range=(1,3))
		X			=	vectorizer.fit_transform(df_raw['doc'])
	#	print(X.shape) # check shape of the document-term matrix
		terms = vectorizer.get_feature_names_out()

		U, Sigma, VT = randomized_svd(X, n_components=n_topics, n_iter=100, random_state=122)

		save_topics(path, terms, VT, n_topics, "topics")
		save_clusters(path, X, U, Sigma, n_topics, "clusters")



if __name__ == "__main__":
	main(sys.argv[1:])
