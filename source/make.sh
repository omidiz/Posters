#!/bin/sh
# ./make.sh posters        draw the artwork, then write every A3 poster and social image
# ./make.sh live           grow the lichen, then write the print files of the live posters
# ./make.sh teaser sunny   render one teaser of the hall, picture and sound
# ./make.sh film wind      the same for a live poster
set -e
cd "$(dirname "$0")"
OUT="${OUT:-..}"
case "$1" in
  posters)
    python3 art.py moon vinyl fish tomato
    for s in egg cactus pawn ball; do python3 art2.py $s; done
    for s in speaker cello crown banana mic knot eye spine; do python3 art3.py $s; done
    python3 social.py
    node render.cjs "$OUT"
    ;;
  live)
    python3 lichen.py
    node live.cjs "$OUT"
    ;;
  teaser)
    n=$(echo "$2" | tr - _); out="$OUT/teasers/$(echo "$2" | tr _ -).mp4"
    mkdir -p "$OUT/teasers"
    case "$n" in
      loud|ha_ha|macbeth) python3 "teaser_$n.py" video "$out" ;;
      *) python3 "teaser_$n.py" video & v=$!
         python3 "teaser_$n.py" audio; wait $v
         python3 "teaser_$n.py" mix "$out" ;;
    esac
    ;;
  film)
    out="$OUT/teasers/happening-anyway"; mkdir -p "$out"
    node film.cjs "$2"
    python3 film_sound.py "$2" "$out/$2.mp4"
    at=9.9; if [ "$2" = fireflies ]; then at=9.27; fi    # just after they have flashed
    ffmpeg -y -loglevel error -ss $at -i "$2-silent.mp4" -frames:v 1 "$out/$2-cover.png"
    ;;
  *) sed -n 2,5p "$0"; exit 1 ;;
esac
