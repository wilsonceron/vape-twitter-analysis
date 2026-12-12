#!/usr/bin/python3
"""Batch Google Vision label detection over a folder of images.

Walks an input directory, calls the Google Cloud Vision
``label_detection`` API for each image and writes an image-by-label
score matrix as a semicolon-separated CSV. Credentials come only
from the environment (``GOOGLE_APPLICATION_CREDENTIALS``); no key
file is part of this repository.
"""

import argparse
import io
import os
import sys

from argparse import RawTextHelpFormatter
from google.cloud import vision


def	readOptions():
	"""Parse the input-directory and output-prefix arguments."""

	status = False

	parser = argparse.ArgumentParser(description = "Basic Usage",formatter_class=RawTextHelpFormatter)
	parser.add_argument("-i"	,	"--input"		, help = "input dir"		, required = True	, default = "")
	parser.add_argument("-o"	,	"--output"		, help = "Output file name"	, required = True	, default = "")

	argument = parser.parse_args()

	if argument.input and argument.output:
		status = True

	if not status:
		print("Maybe you want to use -h for help")
		status = False 

	return {"success":status, "input":argument.input,"output":argument.output}


def	save_images_report(outputfile, all_labels, all_images):
	"""Write the image-by-label score matrix to a CSV report."""
	all_labels	=	list(set(all_labels) )
	f = open(outputfile+"_vision_report.csv", "w")
	f.write("Class;file_name;")
	for i in range(len(all_labels)-1):
		f.write(all_labels[i])
		if i < (len(all_labels)-2):
			f.write(";")
		else:
			f.write("\n")	
	
	for image in all_images:
		f.write(image.get("class")+";"+image.get("file_name")+";")	
		for i in range(len(all_labels)-1):
			if all_labels[i] in	image.keys():
				f.write(str(image.get(all_labels[i])))
			else:
				f.write("0")	
								
			if i < (len(all_labels)-2):
				f.write(";")
			else:
				f.write("\n")

	f.close()		


def main(argv):
	"""Label every image under the input directory via Google Vision."""
	
	
	result	=	readOptions()

	if	not result.get("success"):
		exit(1)

	input_dir	=	result.get("input")
	outputfile	=	result.get("output")
	if input_dir.endswith('/'):
		input_dir	=	input_dir[:-1]
	
	
	# Instantiates a client
	client = vision.ImageAnnotatorClient()


	all_labels	=	[]
	all_images	=	[]

	count	=	0
	for path, currentDirectory, files in os.walk(input_dir):
		print("Folder: "+str(count))
		for file in files:
			success	=	True
			for my_dir in path.split("/"):
				if my_dir.startswith(".") or file.startswith("."):
					success	=	False
					break
			if success:
				file_path	=	os.path.join(path, file)
				with io.open(file_path, 'rb') as image_file:
					content = image_file.read()


				file_name	= file_path.split(input_dir,1)[1]
				my_class	= file_name[1:].split("/",1)[0]
				
				image_dict	=	{}
				image_dict['file_name'] = file_name
				image_dict['class'] = my_class
				print("\tProcessing file: "+file_name+"...")
				image = vision.Image(content=content)
				response = client.label_detection(image=image)
				labels = response.label_annotations

				for label in labels:
					all_labels.append(label.description)
					image_dict[label.description]	=	label.score

				all_images.append(image_dict)
		count = count + 1		
	
	save_images_report(outputfile, all_labels, all_images)


if __name__ == "__main__":
	main(sys.argv[1:])
