#!/usr/bin/env bash
python main.py --help
python main.py -i data/values.txt -o data/output.txt --mode process --min-value 10 --max-value 20 -v
python main.py -i data/values.json --mode analyze --outlier-threshold 50 --normalize minmax
python main.py -i data/values.txt --mode stats
