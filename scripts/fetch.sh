#!/bin/zsh
cd ./raw
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
for y in {2015..2027}; do
  f=league_$y.html; [ -s $f ] || { curl -s -m 40 -A "$UA" -o $f "https://www.basketball-reference.com/leagues/NBA_${y}_per_game.html"; echo "$f $(wc -c <$f)"; sleep 3.6; }
done
for y in {2027..2015}; do for t in ATL BOS BRK CHO CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHO POR SAC SAS TOR UTA WAS; do
  f=${t}_$y.html; [ -s $f ] && continue
  curl -s -m 40 -A "$UA" -o $f "https://www.basketball-reference.com/teams/$t/$y.html"; echo "$f $(wc -c <$f)"; sleep 3.6
done; done
echo DONE
