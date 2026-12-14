#!/bin/sh
# Uso: ./montar_final.sh <video_do_euler.mp4>  -> reel_final_com_euler.mp4
set -e
python3 intro.py "$1"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 intro_mudo.mp4)
W=$(python3 -c "print(int(($D-0.12)*1000))")
ffmpeg -loglevel error -y -f lavfi -i "anoisesrc=d=0.4:c=pink:a=0.5" -af "highpass=f=300,lowpass=f=6000,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.25,volume=0.3" -ar 44100 -ac 2 whoosh.wav
ffmpeg -loglevel error -y -i intro_mudo.mp4 -i intro_audio.wav -ss 8.20 -i reel_agendar_natal_tutorial.mp4 -i whoosh.wav -filter_complex "\
[0:v]fps=30,format=yuv420p,setsar=1[v0];[2:v]fps=30,format=yuv420p,setsar=1,setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0[v];\
[1:a]aresample=44100,aformat=channel_layouts=stereo[a0];[2:a]aresample=44100,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a1];\
[a0][a1]concat=n=2:v=0:a=1[ac];[3:a]adelay=$W|$W[w];[ac][w]amix=inputs=2:normalize=0:duration=first[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -movflags +faststart reel_final_com_euler.mp4
rm -f whoosh.wav intro_mudo.mp4 intro_audio.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 reel_final_com_euler.mp4
