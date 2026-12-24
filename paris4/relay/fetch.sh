set -eu
for id in 20260623143441 20260701183126;do
 url=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHercParis4/segments/$id-w038-045/ink-detection/downsampled/PHercParis4-$id-2.4um-0.22m-78keV-volume-20260411134726-20260417190342-new_canon_autoresearch_recipe-tile256-stride128-ds8.jpg
 curl --retry 2 -fsSL "$url" -o $id.jpg
done
head -2 pinned.sha256 | sha256sum -c -
