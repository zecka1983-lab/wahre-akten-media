#!/bin/bash
# teka.sh NUM... : download Tekniska slide images to ./tNUM.jpg
for n in "$@"; do
 id=arkivkopia.se-digmus-tek-TEKA0$n
 f=$(curl -s -m 60 "https://archive.org/metadata/$id" | python3 -c "import json,sys;d=json.load(sys.stdin);print([x['name'] for x in d['files'] if x['name'].endswith('.jpg') and not x['name'].endswith('_thumb.jpg') and x['name']!='__ia_thumb.jpg'][0])")
 curl -s -L -m 120 -o t$n.jpg "https://archive.org/download/$id/$f" &
done; wait
