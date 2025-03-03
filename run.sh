#!/bin/sh

files=$(ls etc)

for f in ${files}; do
	echo "running with etc/${f}"
	python do_testing.py "etc/${f}" &
done
